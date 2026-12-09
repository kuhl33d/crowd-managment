Yes, people have built this, both as hobby projects and as serious research.

**The "God's Eye" thing you saw**

That's probably Bilawal Sidhu's **God's Eye View** (formerly called WorldView). It's open source under the MIT license, and it was trending on GitHub in August 2026. It's a browser-based 3D globe that combines live public data: aircraft, ships, satellites, earthquakes, traffic, and public cameras. For CCTV specifically, the feeds aren't just webcam embeds, they get projected into the 3D city, with coverage over places like Austin, London, and California. It also has a viewshed mode that draws each camera's estimated coverage volume, showing where it reaches and where it goes blind. It only uses public camera feeds that governments and agencies already publish, not private CCTV.

Palantir is a different thing. It's a data-integration platform sold to governments and enterprises, not a camera-to-map tool, and none of it is open source.

**The underlying technique (2D mapping from CCTV)**

This is a well-studied computer vision problem called multi-camera tracking. The usual pipeline looks like this:

1. **Detect and track** objects within each camera, e.g. with YOLO and DeepSORT. One paper does exactly this for each view before assigning global IDs.
2. **Calibrate with a homography.** You pick matching points between the camera image and a top-down map or floor plan, which gives you a transform from pixels to map coordinates. One challenge team chose correspondences between camera frames and the top-down map, then used semi-automatic Perspective-n-Point calibration.
3. **Use the ground-plane assumption.** People are assumed to touch the ground at a single point, so a 2D homography can map positions between views or onto a shared plane.
4. **Re-identify across cameras** so the same object keeps one ID when it moves from one camera to the next.

There's also research on making setup easier. For example, SoFIT localizes cameras automatically, builds the floor map from people's movement, and then tracks occupants on it.

**Where to look if you want to build one**

- Search GitHub for "multi-camera tracking homography" or "bird's eye view mapping."
- The AI City Challenge (Multi-Camera People Tracking track) is a good source of datasets and papers.
- A simple starting point is OpenCV's `findHomography` plus YOLO, tracking vehicles or people on a parking lot or warehouse floor plan you own or have permission to use.

One caution: pointing this at identifying or following specific individuals in public is a real privacy and legal issue in many places. Occupancy counting, traffic analysis, and anonymized flow maps are the safer use cases.

Do you want to build something like this yourself? If so, tell me the setting (indoor, traffic, a single building) and I can sketch a concrete approach.

Sources:
- [God's Eye View README](https://raw.githubusercontent.com/bilawalsidhu/gods-eye-view/main/README.md)
- [God's Eye View on GitHub](https://github.com/RichKingsASU/roadrunner)
- [Vk.ru GitHub daily feed](https://vk.ru/@github_daily-rss-1714609803-2129336523)
- [Tracking Grow-Finish Pigs Across Large Pens Using Multiple Cameras](https://arxiv.org/pdf/2111.10971)
- [Multi-camera people tracking (Springer)](https://rd.springer.com/content/pdf/10.1007/978-3-642-35749-7_10.pdf)
- [Anchor-Guided Clustering multi-camera tracking](https://arxiv.org/pdf/2304.09471)
- [SoFIT (NSF PAR)](https://par.nsf.gov/servlets/purl/10416035)