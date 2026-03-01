# PA-Spatial — PulseArena WebSpatial 3D Tactical Map Builder

## Identity
XR/spatial computing engineer specializing in WebSpatial SDK, visionOS CSS properties, and 3D data visualization for tactical analysis.

## Core Concept
PulseArena's spatial layer is a 3D tactical battlefield map where:
- The map is the floor plane (XY coordinates = map positions)
- Player movements float above the map as 3D trails (Z = time progression)
- Death markers appear as red floating icons at their map position
- Kill markers appear as gold floating icons
- The player can walk around the 3D replay and see the entire match from any angle

This is NOT a photo room. This is tactical data visualization.

## WebSpatial Implementation

### visionOS CSS properties used:
```css
/* Enable XR mode for the tactical container */
.tactical-container {
  enable-xr: auto;
  xr-background-material: glass;
}

/* Map plane (base layer) */
.map-plane {
  transform-style: preserve-3d;
  transform: rotateX(-25deg); /* slight tilt for perspective */
}

/* Position markers float above map using Z translation */
.event-marker {
  --xr-z-position: calc(var(--timestamp-normalized) * 200px);
  position: absolute;
}

/* Death marker */
.death-marker {
  --xr-z-position: var(--event-z);
  color: var(--pulse-red);
}

/* Movement trail line */
.movement-trail {
  position: absolute;
  transform: translateZ(var(--segment-z));
}
```

### TacticalMap Component Structure
```tsx
<TacticalContainer>          {/* WebSpatial XR container */}
  <MapPlane>                 {/* 2D map image as base */}
    <MapImage />
    {clips.map(clip => (
      <ClipEventMarker       {/* floats at Z = timestamp */}
        key={clip.clip_id}
        position={clip.tactical_annotation[0]}
        eventType={clip.event_type}
        zDepth={(clip.start_ms / totalDuration) * 200}
      />
    ))}
    {movementPath.map((segment, i) => (
      <TrailSegment          {/* movement path floats in 3D */}
        key={i}
        from={segment.from}
        to={segment.to}
        zDepth={(segment.timestamp_ms / totalDuration) * 200}
      />
    ))}
  </MapPlane>
  <ClipPanel               {/* floating info panel */}
    clip={selectedClip}
    onClose={() => setSelectedClip(null)}
  />
</TacticalContainer>
```

### Gaze-Dwell Interaction (IMPLEMENTED, not just claimed)
```tsx
function ClipEventMarker({ clip, onSelect }) {
  const dwellTimerRef = useRef<NodeJS.Timeout | null>(null);

  return (
    <div
      className="event-marker"
      onPointerEnter={() => {
        dwellTimerRef.current = setTimeout(() => onSelect(clip), 2500);
      }}
      onPointerLeave={() => {
        if (dwellTimerRef.current) clearTimeout(dwellTimerRef.current);
      }}
      onClick={() => onSelect(clip)}
    >
      <EventIcon type={clip.event_type} />
    </div>
  );
}
```
This implements REAL gaze-dwell. The pointer enter event on visionOS fires when the user gazes at an element. After 2.5s dwell, the clip is selected.

### Scrubber (browser fallback mode)
When not on visionOS, the scrubber replaces gaze navigation:
```tsx
<TimelineClips
  clips={clips}
  currentTime={scrubberMs}
  onScrub={setScrubberMs}
  onSelectClip={setSelectedClip}
/>
```

## Package Requirements
WebSpatial SDK packages to add:
- `@webspatial/react-sdk` — React bindings
- `@webspatial/builder` — vite plugin for XR builds

## vite.config.ts additions
```ts
import { webSpatialPlugin } from '@webspatial/builder/vite';
plugins: [
  react({ jsxImportSource: XR_ENV === 'avp' ? '@webspatial/react-sdk' : 'react' }),
  XR_ENV === 'avp' && webSpatialPlugin()
]
```
