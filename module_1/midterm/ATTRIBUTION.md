# AI and open-source disclosure

OpenAI **ChatGPT/Codex** assisted with code generation/edits, testing utilities, investigation, documentation, this packaging and provisional visual annotations. This is not a claim that the students independently authored every line. The two subgroup members are responsible for review, explanation and acceptance. Human review of AI-generated reference labels is still pending.

| Component | Source and use |
|---|---|
| MediaPipe Tasks Face Landmarker | [Google documentation](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker); [source](https://github.com/google-ai-edge/mediapipe). Pretrained primary detector/landmark model, not trained by this subgroup |
| Primary model bundle | [Official float16 v1 asset](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task); pinned SHA-256 in `module_1/scripts/download_model.py` |
| OpenCV | [OpenCV source](https://github.com/opencv/opencv); decoding, conversion, rendering and DNN execution |
| Backup detector | [OpenCV prototxt](https://github.com/opencv/opencv/blob/4.x/samples/dnn/face_detector/deploy.prototxt); [SSD ResNet-10 weights source](https://github.com/opencv/opencv_3rdparty/tree/dnn_samples_face_detector_20170830) |
| dlib predictor | [Official landmark example](https://dlib.net/face_landmark_detection.py.html); [68-point model](https://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2). Pretrained regression-tree predictor. The example notes iBUG training-data licensing restrictions; this academic use does not establish unrestricted commercial rights |
| Windows dlib binary | [`dlib-bin` on PyPI](https://pypi.org/project/dlib-bin/), third-party build maintained by alesanfra; wheel version/hash retained in `code/fallback/requirements-fallback.txt` |
| NumPy / JSON Schema | [NumPy](https://numpy.org/), [python-jsonschema](https://github.com/python-jsonschema/jsonschema); numeric arrays and output validation |
| Video dataset | [NITYMED](https://datasets.esdalab.ece.uop.gr/), submitted by Nikos Petrellis. Source lists Creative Commons Attribution and requests citation of its associated research |

Dataset citation named by the source: N. Petrellis et al., “High Speed Implementation of the Deformable Shape Tracking Face Alignment Algorithm,” Euromicro DSD 2021, pp. 174–177. Follow the dataset's current attribution/access terms.

The included demonstration is derived from our retained annotated NITYMED outputs. Attribution does not imply endorsement by the dataset creators. Model binaries, raw source clips, Python environments and third-party binary packages are not bundled in this submission. Keep upstream licenses and notices when installing or redistributing dependencies.
