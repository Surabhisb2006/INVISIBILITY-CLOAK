# INVISIBILITY-CLOAK
A real-time Computer Vision project that makes objects wearing a red cloak disappear using Python and OpenCV.

This project is a fun implementation of Computer Vision using Python and OpenCV, inspired by the famous "Invisibility Cloak" from Harry Potter which make red colour invisible.

The idea is simple: when you wear a red cloak (or any chosen color), the program detects that region in the video stream, and seamlessly replaces it with the background, making it appear as if the cloak — and the person wearing it — has become invisible.
You can set the values for your chosen color whichever you want.

🧩 Algorithms Used in the Invisibility Cloak

-BACKGROUND SUBTRACTION

Capture a clean background without the person.

Multiple frames are averaged to reduce flickering and noise.

-COLOR SEGMENTATION IN HSV

Detect the red cloak using HSV color ranges.

More robust than RGB because HSV separates color from brightness.

-MORPHOLOGICAL OPERATIONS

Clean up the cloak mask by removing noise.

Use Opening (erosion + dilation) and Dilation.

Apply Gaussian Blur for smooth edges.

-MASKING AND BLENDING

Extract cloak area from background.

Extract non-cloak area from live frame.

Combine both to give the invisibility effect.



💡 Tech Stack: Python, OpenCV, NumPy
