# Art direction with freeform layers

Read this before composing a new campaign. The agent authors each layout. A direction name describes the visual idea and never selects a mandatory template. Analyze the local reference and assets first. Decide which feature drives recognition, such as an off-center portrait, a ring of lettering or a rhythmic series of cuts. Keep a single relationship and invent the rest to fit the brief. Do not use reference pixels as output layers.

Sketch in canvas coordinates using quick previews. Consider the protected region around faces and logos. Vary the underlying visual structure across options. Keep a trustworthy set of shared brand facts. Use a short hierarchy for small screens. Avoid new event claims and check all prices, dates, URLs and units.

## Format

Place the assets and the following example files inside one project folder. Each scene is NAME.json alongside NAME.style.json, a style report from inspect. The optional reference field must equal the style sha256. The optional concept field explains the change of direction. The origin is the upper left. Later layers draw on top. The local renderer requires Windows TTF files. Use a photo or asset file for photographic content.

~~~json
{
  "canvas":[1080,1080],
  "assets":{"runner":"assets/runner.jpg","logo":"assets/brand.png"},
  "copy":{"headline":"UPHILL"},
  "layers":[
    {"kind":"rect","box":[0,0,1080,1080],"fill":"#101827"},
    {"kind":"image","asset":"runner","box":[0,0,1080,960],"clip":"M0 0 H1080 V700 L0 940 Z"},
    {"kind":"image","asset":"logo","logo":true,"box":[860,45,145,150]},
    {"kind":"text","text":"{headline}","x":55,"y":980,"size":155,"width":920,"font":"impact.ttf","fill":"#FFFFFF"}
  ]
}
~~~

- Text uses an absolute baseline. Set align to start, middle or end. Width limits the fit. Use tracking in pixels. Set minSize to stop shrinking before readability suffers. Escape literal braces by doubling them.
- Vector layers use path with SVG d, circle with circle [cx,cy,r], or rect with box [x,y,width,height] and optional radius. Supply fill, stroke and weight. Use gradient as [offset,hex,opacity] stops and axis as normalized [x1,y1,x2,y2].
- Add rotate [degrees,pivotX,pivotY], clip with SVG path data, opacity and a unique id to any layer. Image focus accepts SVG alignment such as xMaxYMid. Use logo true for transparency and meet fitting.
- For a campaign use {"title":"Series","copy":{"headline":"ASCENT"},"posts":[{"name":"cover","title":"Uphill","preview":"assets/reference.jpg"}]}. A post may override copy and assets. Precedence is post, campaign, scene. Preview is a small local inspiration thumbnail for the review gallery only.
- Run ./rea.ps1 create NAME.style.json NAME.json -o OUTPUT or ./rea.ps1 series campaign.json -o OUTPUT. Recheck all flattened previews, SVG text bounds, reference separation and logo contrast. Keep the new work independent of the campaign examples.

