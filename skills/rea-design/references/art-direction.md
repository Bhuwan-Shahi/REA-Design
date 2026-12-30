# Art direction

Read the reference as a set of choices. Identify one relationship to transfer (for instance type following a diagonal), one brand anchor (such as an existing race mark), and one deliberate departure (such as a different viewpoint). Test two thumbnail concepts when the user requests exploration. Pick the stronger one for an individual deliverable. Use new copy with a distinct voice. Verify the final facts against the supplied brief.

A human-readable style.json includes measured contrast, alignment, headline angle, font rankings, quieter corners, optional script candidates and visual review. A quiet corner of a reference is not necessarily empty in the target photo. Reassess it on the new asset.

## Structured starting points

Use diagonal for uphill motion with clear upper-left sky. Editorial needs a right-hand subject. Hero keeps the lower third for type. Use custom geometry when these overlap a face, sponsor, foreground gesture or finish line. Preserve brand color and typography over inferred reference colors.

Example brief for the portrait compositor

~~~json
{
  "brand":"TRAIL SERIES",
  "title":["ONE MORE","RIDGE"],
  "photo":"runner.jpg",
  "logo":"logo.png",
  "accent":"#DB1245",
  "highlight":"#FFE655",
  "location":"POKHARA, NEPAL",
  "details":"MOUNTAIN RUN",
  "link":"Trail series",
  "focus":"xMidYMid"
}
~~~

Keep the assets relative to this brief. Optional direction overrides the inferred starting point. For diagonal compositions set angle between -16 and -6 degrees. The compositor uses local Impact and Arial and outputs post.svg and post.png at 1080 by 1350. Use a shaping-capable renderer for new Nepali copy. Prefer the brand vector or transparent logo for lettering.

## Verification

Check the lower edge of the type against the athlete. Check if a logo crosses a bright cloud. Read statistics in spatial order. Compare native and thumbnail legibility. If a reference has a visual effect, describe the resulting contrast or edge behavior. Do not infer exact filter settings. A high match on the installed font list is a candidate only.
