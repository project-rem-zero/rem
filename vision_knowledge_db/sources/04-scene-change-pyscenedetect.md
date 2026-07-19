---
title: Scene-change detection
project: rem
kb: vision
---

# Scene-change detection

- PySceneDetect: https://www.scenedetect.com/ , https://www.scenedetect.com/docs/latest/api/detectors.html
  - detect-content / detect-adaptive: HSV content diff (accurate, heavier).
  - detect-hash (pHash): grayscale perceptual hash, Hamming distance normalized by hash size, threshold 0.0-1.0 (lower=more sensitive); cheap; color-blind (grayscales).
  - detect-threshold: fade detection.
  - No CLIP/embedding detector shipped; embedding-distance is a separate DIY option for semantic change.

## Related
[[04-scene-change-detection]] [[10-phash-pregate-before-vlm]] [[enrich-coverage-87e61aa912ed]] [[enrich-coverage-f6231abce0a5]] [[enrich-coverage-d75268b87ea8]] [[enrich-coverage-3f2420dff947]] [[enrich-coverage-6882d5bcbf64]] [[enrich-coverage-ef1a3291c1fd]]
