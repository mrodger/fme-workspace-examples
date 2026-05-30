# Clipper Workspace — Documentation

**File:** `workspaces/clipper.fmw`  
**FME Version:** 2026.1.2 Build 26124  
**Generator:** `gen_fmw_v2.py` → `gen_clipper()`

---

## Purpose

Demonstrates spatial point-in-polygon classification using FME's ClipperFactory. All geometry is created inline from WKT — no external dataset reader required. Output is four CSV files corresponding to the four ClipperFactory output ports.

This is not a toy: the same pattern scales to real spatial data by replacing the Creator/AttributeCreator pipeline with a reader (shapefile, GeoJSON, PostGIS, etc.).

---

## Pipeline

```
Creator ──► AttributeCreator ──► clipper_geom ──┐
                                                  ├──► ClipperFactory ──► INSIDE    ──► inside_point.csv
Creator ──► AttributeCreator ──► candidate_geom ─┤                   ──► OUTSIDE   ──► outside_point.csv
                                                  │                   ──► REMNANTS  ──► remnant_point.csv
Creator ──► AttributeCreator ──► candidate_geom ─┘                   ──► REJECTED  ──► rejected_point.csv
```

**Three input streams:**
1. Polygon (clipper boundary) — NZ North Island bounding box
2. Auckland point — expected inside
3. Dunedin point — expected outside

---

## Geometry Details

All geometry is defined as WKT strings, then converted to FME native geometry via `@OGCGeometry(from_attribute,wkt,<attr>)`.

| Feature    | WKT                                                        | Role      |
|------------|-------------------------------------------------------------|-----------|
| Bbox       | `POLYGON ((172 -38, 177 -38, 177 -34, 172 -34, 172 -38))` | CLIPPER   |
| Auckland   | `POINT (174.76 -36.85)`                                     | CANDIDATE |
| Dunedin    | `POINT (170.50 -45.87)`                                     | CANDIDATE |

---

## FME Transformers

| ID | Type             | Version | Role                                      |
|----|------------------|---------|-------------------------------------------|
| 1  | Creator          | 7       | Generates null-geom feature for polygon   |
| 2  | AttributeCreator | 11      | Stamps bbox WKT; converts to geometry     |
| 3  | Creator          | 7       | Generates null-geom feature for Auckland  |
| 4  | AttributeCreator | 11      | Stamps Auckland WKT; converts to geometry |
| 5  | Creator          | 7       | Generates null-geom feature for Dunedin   |
| 6  | AttributeCreator | 11      | Stamps Dunedin WKT; converts to geometry  |
| 7  | Clipper          | 16      | Classifies candidates against clipper     |

**Clipper parameters:**
- `MULTIPLE_CLIPPERS: YES`
- `CLIPPERS_FIRST: NO`
- `OVERLAPPING_CLIPPERS: CLIP_OUTSIDE`
- `BOUNDARY_CASES: INSIDE` (points on boundary count as inside)
- `INVALID_PARTS_HANDLING: REJECT_WHOLE`

---

## Output

Default output directory: `/tmp/clipper_output/`

| File               | Contents                        | Expected rows |
|--------------------|---------------------------------|---------------|
| inside_point.csv   | Points inside the clipper bbox  | Auckland (1)  |
| outside_point.csv  | Points outside the clipper bbox | Dunedin (1)   |
| remnant_point.csv  | Degenerate clip fragments       | (empty)       |
| rejected_point.csv | Invalid geometry                | (empty)       |

Columns in each file: `name`, `geom_wkt`

---

## Running

```bash
# Default output
fme workspaces/clipper.fmw --FME_LAUNCH_VIEWER_APP NO

# Custom output directory
fme workspaces/clipper.fmw DestDataset_CSV=/path/to/output --FME_LAUNCH_VIEWER_APP NO
```

Expected result:
```
Translation was SUCCESSFUL with 0 warning(s) (2 feature(s) output)
```

---

## Workbench Screenshot

![Clipper canvas](../screenshots/clipper.png)

---

## Known Gotchas

**All four output ports must be routed.** ClipperFactory segfaults (exit 139) if the REMNANTS or REJECTED port fires but has no consumer. The workspace routes all four ports to CSV writer feature types, even if those CSVs will be empty. Do not remove the remnant_point or rejected_point writer nodes.

**WKT commas inside polygons are literal, not encoded.** FME's `@SupplyAttributes(ENCODED,...)` uses `\,` as a comma escape in most contexts, but commas inside WKT parentheses are parsed literally (FME counts nesting depth to distinguish). Using `\,` inside a WKT polygon string will produce null geometry.

---

## Extending This Pattern

To use real data instead of inline WKT:
1. Replace the three Creator+AttributeCreator chains with actual readers
2. Route one reader's output to `INPUT CLIPPER FEATURE_TYPE <type>`
3. Route the other reader's output to `INPUT CANDIDATE FEATURE_TYPE <type>`
4. Retain the four output-port writer connections
