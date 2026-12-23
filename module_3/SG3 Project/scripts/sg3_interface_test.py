
import json
from pathlib import Path

from sg3_yawn_detector import SG3YawnDetector

ROOT = Path(__file__).resolve().parent

print("=" * 65)
print("SG-3: MODULE IMPLEMENTATION AND INTERFACE TESTING")
print("=" * 65)

print("\nAccepted mouth landmark indices:")
print([13, 14, 82, 87, 312, 317, 61, 291])

passed = 0
total = 4

# TEST 1 AND 2: Official SG-1 fixtures

fixtures = [
    ("Valid face input", "sg1_v1_ok.json", True),
    ("No face input", "sg1_v1_no_face.json", False)
]

for name, filename, expected_valid in fixtures:

    print("\n" + "-" * 65)
    print("TEST:", name)
    print("Input file:", filename)

    try:
        with open(ROOT / filename, "r", encoding="utf-8") as f:
            record = json.load(f)

        detector = SG3YawnDetector()
        result = detector.process(record)

        print("\nSG-3 Output:")
        print(json.dumps(result, indent=4))

        success = (
            result["frame_id"] == record["frame_id"]
            and result["timestamp_ms"] == record["timestamp_ms"]
            and result["face_valid"] == expected_valid
            and result["mouth_valid"] == expected_valid
            and result["yawn_active"] is False
            and result["yawn_count"] == 0
        )

        if expected_valid:
            success = success and result["mar"] is not None
        else:
            success = success and result["mar"] is None

        if success:
            passed += 1
            print("\nRESULT: PASS")
        else:
            print("\nRESULT: FAIL")

    except Exception as error:
        print("RESULT: FAIL")
        print("Error:", error)


# TEST 3 AND 4: Invalid input handling

invalid_inputs = [
    ("Empty input", {}),
    ("Malformed input", {
        "frame_id": 1,
        "landmarks_xy_normalized": [[0.5, 0.4]]
    })
]

for name, record in invalid_inputs:

    print("\n" + "-" * 65)
    print("TEST:", name)

    detector = SG3YawnDetector()

    try:
        result = detector.process(record)
        print("RESULT: FAIL - Invalid input accepted")

    except (ValueError, TypeError, KeyError) as error:
        print("Invalid input correctly rejected.")
        print("Error:", str(error))
        print("RESULT: PASS")
        passed += 1

    except Exception as error:
        print("RESULT: FAIL - Unexpected error")
        print(error)


# FINAL SUMMARY

print("\n" + "=" * 65)
print("FINAL TEST SUMMARY")
print("=" * 65)

print("Total tests:", total)
print("Passed:", passed)
print("Failed:", total - passed)
print(f"Test pass rate: {passed / total * 100:.2f}%")

if passed == total:
    print("SG-3 INTERFACE TESTING: SUCCESSFUL")
else:
    print("SG-3 INTERFACE TESTING: REVIEW REQUIRED")

print("=" * 65)

if passed != total:
    raise SystemExit(1)
