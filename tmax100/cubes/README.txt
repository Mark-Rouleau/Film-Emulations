TMax100 .cube LUTs, release 1.3

Each Lightroom profile as a 3D LUT, same model, in three color spaces (0.18.0).
A .cube file has no color-space tag: pick the version that matches your document.
  cubes/              sRGB / Rec.709 (sRGB curve), 33 points - sRGB documents and Rec.709 video
  cubes/Display P3/   Display P3 (sRGB curve), 33 points - Display P3 documents
  cubes/ProPhoto/     ProPhoto RGB (gamma 1.8), 65 points - ProPhoto RGB documents
Results depend on the app: the LUTs are built on Lightroom's Adobe Standard rendering, and other apps'
raw rendering can differ. Apply to a neutral rendering of a raw file with your own exposure; the LUT does
the black-and-white conversion, filter and film tone. Grain and film sharpness are not included.
See TMax100_for_Lightroom_Guide.pdf, 'Using the LUTs in other software'.
