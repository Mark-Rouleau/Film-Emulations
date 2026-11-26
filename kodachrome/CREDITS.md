# Credits and sources

Measurement sources (used for color statistics only; no images are included in this repository):

- **Library of Congress**, Prints & Photographs Division: Farm Security Administration / Office of War Information color
  photographs (1939-45) and the John Margolies Roadside America photograph archive (1974-2008).
- **Indiana University Libraries**, Charles W. Cushman Photograph Collection.
- About 200 **Creative Commons**-licensed scans of 1960s-80s Kodachrome slides shared online by their owners.
- A private collection of family slides (1939-55), photographed as camera copies.
- **Art Institute of Chicago** and **Minneapolis Institute of Art** collection images of dye-transfer and Cibachrome
  prints (analysis of the print presets only).

Published data:

- **Eastman Kodak Company**, publications E-55 (Kodachrome 25, 64 and 200 Professional) and E-88 (Kodachrome 64),
  June 2009. The curves in `data/` are our own traces of these PDFs.
- **Kodak** Q-60 K3 Kodachrome target reference data (1999:10 batch) - used for the gamut limit; not redistributed.
- **Ilford** Ilfochrome Classic datasheet (2003) - print preset check.
- **Adobe** DNG SDK default tone table - used during development to model Lightroom's rendering; not redistributed.

Methods and cross-checks:

- **Oklab** color space, Björn Ottosson.
- **Spektrafilm** (open-source film simulation): its Kodachrome 64 model was used as an independent cross-check of the
  exposure-dependent hue drift. None of its code or data is included in, or was used to build, these profiles.
- Ctein (ctein.com, The Online Photographer) on dye transfer printing; filmcolors.org; the Photrio forum.
