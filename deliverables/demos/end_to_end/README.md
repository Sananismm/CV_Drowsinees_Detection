# Working Jetson prototype demo

The academic submission uses the [SG6 live dashboard recording](../../../embedded_6/midterm/SG6_Demo_Final.mp4). The approximately 22-second clip shows the dashboard reaching WARNING and DROWSY. Startup, deployment setup and physical alert actuation are outside its recorded scope.

## Procedure for recording a full walkthrough

Use an actual Jetson Orin Nano and a consenting stationary volunteer. Secure authorization for public distribution or provide an instructor-accessible private link. Avoid personal information, terminal secrets and identifiable footage without permission.

1. Start the recording before launch. Show the Jetson board and connected camera, then the checked-out revision using `git rev-parse HEAD`. Show device and camera discovery with `./scripts/doctor.sh --camera 0 --frames 5`.
2. Run `./scripts/run_driveguard.sh --camera 0`. Show LIVE CAMERA, the camera view and landmark overlay, and identify SG1 through SG6.
3. Show normal eyes, a natural blink, a deliberate stationary eye closure, and a sustained mouth opening. Point out EAR, MAR, closure duration, the closed-eye fraction, long-blink/yawn counts, evidence score and actual decision. If closure is missed, state the observation directly and keep it in the recording.
4. Move outside the field of view, show unavailability, then return and show the actual recovery. Open Events and Diagnostics. If replay is needed to illustrate a software buzzer request, label it synthetic and use a separate capture of `./scripts/run_demo.sh drowsy`. Only show physical actuation following approved hardware verification.
5. Stop cleanly. Save as `DriveGuard_End_to_End_Jetson.mp4`. Supply the capture date, full commit SHA, device, source mode, missing behaviors and access permissions. Verify playback from startup through shutdown and record the file SHA-256.
