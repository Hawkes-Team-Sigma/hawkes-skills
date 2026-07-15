# Graph Builder Schema Reference

How to wire visual graphics (graphs, plots, coordinate diagrams) into a writer JSON for QB. This is the format Hawkes' Graph Builder uses — the XML lives inside `visuals[i].xml` in the writer JSON.

## When to use a graph

You need a `visuals` entry whenever the question requires a coordinate plane, function plot, geometric figure, or any 2D graphical element rendered to scale. Examples:
- Calculus questions showing curves and shaded regions (area between curves)
- Algebra/precalc questions showing piecewise functions, lines, points
- Stats questions showing scatter plots or histograms
- Geometry questions with coordinate-plane figures

If you just need a static image (e.g., a screenshot or a textbook diagram), use a regular `<img>` tag in the `questionStatement` HTML instead — this graph format is for *interactive, parametric* graphs that update per iteration.

## File structure

In the writer JSON top level, `visuals` is an array. Each entry has:

```json
{
  "type": "graph",
  "index": 0,
  "graphId": "<unique-uuid>",
  "xml": "<graph>...</graph>",
  "ariaLabel": "Plain-English description of what the graph shows",
  "content": ""
}
```

- **`type`**: always `"graph"` for parametric graphs
- **`index`**: 0 for the first graph in the question; increment if you have multiple graphs
- **`graphId`**: any unique UUID (use `uuidgen` or any UUID generator)
- **`xml`**: the Graph Builder XML payload (see structure below)
- **`ariaLabel`**: accessibility description — required for screen readers; describe the visible elements in plain language
- **`content`**: leave empty `""`

## XML structure overview

```xml
<graph>
  <isqagraph>true</isqagraph>     <!-- must be true for QB graphs -->
  <grid>
    <type>cartesian</type>         <!-- coordinate plane type -->
    <visible>true</visible>
    <size>medium</size>            <!-- small, medium, large -->
    <cartesian>
      <xmin>...</xmin>             <!-- viewport bounds (can use @Variable refs) -->
      <xmax>...</xmax>
      <ymin>...</ymin>
      <ymax>...</ymax>
      <xinterval>1</xinterval>
      <yinterval>1</yinterval>
      <autofit>true</autofit>
      <unitratio>1</unitratio>
    </cartesian>
    <axis>
      <visible>true</visible>
      <horizontal>...</horizontal>
      <vertical>...</vertical>
    </axis>
  </grid>
  <graphobjects>
    <!-- one or more shape elements -->
  </graphobjects>
  <template></template>
</graph>
```

## Shape elements (inside `<graphobjects>`)

### `<curve>` — polynomial, exponential, log, etc.

```xml
<curve id='polynomial1'>
  <type>curve</type>
  <definedby>polynomial</definedby>
  <visible>true</visible>
  <stroke>solid</stroke>             <!-- solid, dashed -->
  <extend>both</extend>              <!-- left, right, both, neither -->
  <color>primaryblue</color>         <!-- primaryblue, secondaryred, etc. -->
  <correctness>nostate</correctness>
  <interactiverole>norole</interactiverole>

  <polynomial id='polynomial1'>
    <coefficients>0,@Variable.var[C],@Variable.var[B],@Variable.var[A]</coefficients>
    <type>coefficients</type>
  </polynomial>

  <domain>
    <min><value>@Variable.var[E]</value><endpoints>none</endpoints></min>
    <max><value>@Variable.var[G]</value><endpoints>none</endpoints></max>
    <updateondrag>true</updateondrag>
  </domain>

  <description>Plain-English description for accessibility.</description>
  <shapeType>Polynomial</shapeType>
  <graphObjectType>curve</graphObjectType>
</curve>
```

**Coefficients order**: lowest-degree first. For `y = ax³ + bx² + cx + 0`, coefficients are `0,c,b,a` (constant, x, x², x³).

### `<parabola>` — defined by 3 points

```xml
<parabola id='parabola1'>
  <type>parabola</type>
  <orientation>vertical</orientation>      <!-- vertical or horizontal -->
  <definedby>points</definedby>
  <stroke>solid</stroke>
  <extend>neither</extend>
  <visible>true</visible>
  <color>primaryblue</color>

  <point id='parabola1point1'>             <!-- left endpoint -->
    <type>endpoint</type>
    <displaystyle>open</displaystyle>      <!-- open or closed circle -->
    <x>@Variable.var[A]</x>
    <y>@Variable.var[B]</y>
    <visible>true</visible>
    <color>primaryblue</color>
  </point>

  <point id='parabola1point2'>             <!-- vertex -->
    <type>point</type>
    <displaystyle>closed</displaystyle>
    <x>@Variable.var[C]</x>
    <y>@Variable.var[D]</y>
    <visible>false</visible>               <!-- hide if you don't want it shown -->
  </point>

  <point id='parabola1point3'>             <!-- right endpoint -->
    <type>endpoint</type>
    <displaystyle>open</displaystyle>
    <x>@Variable.var[E]</x>
    <y>@Variable.var[F]</y>
    <visible>true</visible>
  </point>

  <shapeType>parabola</shapeType>
</parabola>
```

### `<line>` — straight line, defined by two points

```xml
<line id='line1'>
  <type>line</type>
  <definedby>twopoint</definedby>
  <stroke>solid</stroke>
  <extend>neither</extend>
  <visible>true</visible>
  <color>primaryblue</color>

  <domain>
    <min><value>@Variable.var[J]</value><endpoints>none</endpoints></min>
    <max><value>@Variable.var[K]</value><endpoints>none</endpoints></max>
    <updateondrag>true</updateondrag>
  </domain>

  <point id='line1point1'>
    <type>endpoint</type>
    <displaystyle>open</displaystyle>
    <x>@Variable.var[E]</x>
    <y>@Variable.var[G]</y>
  </point>
  <point id='line1point2'>
    <type>endpoint</type>
    <displaystyle>open</displaystyle>
    <x>@Variable.var[H]</x>
    <y>@Variable.var[I]</y>
  </point>

  <shapeType>line</shapeType>
</line>
```

### `<point>` — standalone marker

Use for highlighting specific points (intersections, jump discontinuities, holes). Examples: a closed dot at a jump discontinuity to show the function value, an open circle at a removable hole.

```xml
<point id='closedDotJump'>
  <type>point</type>
  <displaystyle>closed</displaystyle>      <!-- closed=filled, open=hollow -->
  <x>@Variable.var[E]</x>
  <y>@Variable.var[L]</y>
  <visible>true</visible>
  <color>primaryblue</color>
  <shapeType>point</shapeType>
  <graphObjectType>point</graphObjectType>
</point>
```

## Variables in the XML

Anywhere a numeric value appears in the XML, you can substitute `@Variable.var[X]` to make it iteration-dependent. Common substitutions:

| Field | Example |
|-------|---------|
| Viewport bounds | `<xmin>@Variable.var[N]</xmin>` |
| Coordinates | `<x>@Variable.var[A]</x><y>@Variable.var[B]</y>` |
| Domain bounds | `<min><value>@Variable.var[E]</value>...</min>` |
| Polynomial coefficients | `<coefficients>0,@Variable.var[C],@Variable.var[B],@Variable.var[A]</coefficients>` |

This is the same `@Variable.var[X]` syntax used elsewhere in the writer JSON (questionStatement, MC text, etc.) — NOT the `\variable[var][X]` LaTeX form (that's only for FR answer values).

## The `expressions` field (math expressions used in answers/text)

Separate from `visuals`, the `expressions` array holds parametric math expressions (LaTeX + MathML pairs) you can reference in MC text, FR values, or solution HTML. Each entry has:

```json
{
  "id": "<uuid>",
  "index": 0,
  "value": "\\displaystyle\\int_{\\variable[var][E]}^{0}\\left(\\dfrac{...}{2}\\right)dx",
  "mathml": "<math xmlns=\"http://www.w3.org/1998/Math/MathML\" display=\"inline\">...</math>"
}
```

- **`value`**: LaTeX representation (used by the math evaluator)
- **`mathml`**: MathML representation (rendered visually)

Both should describe the same expression. The Graph Builder UI in QB Writer can generate both for you simultaneously when you author the expression.

## Color palette

Hawkes uses a specific named-color palette (don't use raw hex codes):

| Name | Use |
|------|-----|
| `primaryblue` | Default for curves, lines, parabolas |
| `secondaryred` | Highlighted/comparison curve, shaded region edge |
| `primarygreen` | Third curve in multi-curve plots |
| `primaryorange` | Fourth curve |

## Reference files in this folder

The `case_studies/` folder includes two real-world examples you can study:

| File | What it demonstrates |
|------|---------------------|
| `CLC_2_5_1a_REFERENCE_piecewise.json` | **Piecewise function**: parabola (left side, with open endpoints) + line (right side) + standalone closed dots for jump discontinuity and hole. Good template for continuity / piecewise questions. |
| `CLC_5_5_54Bonus2_REFERENCE_cubic_curves.json` | **Two intersecting curves**: cubic (defined by polynomial coefficients) + parabola (defined by 3 points, with shaded region). Good template for area-between-curves / definite-integral questions. |

Both files include the full writer JSON — graph XML in `visuals[0].xml`, math expressions in `expressions`, and full SBS solution wording — so you can copy-paste the patterns into a new question.

## Generating graphs from Python (alternative)

If the SME hasn't authored the XML manually, you can use the Python renderers in `../renderers/`:

- **`graph_renderer.py`** — generate coordinate-plane graphs (functions, regions, points)
- **`chart_renderer.py`** — generate data charts (bar, line, pie, scatter)

These output SVG which you embed as static images via `<img>` in the `questionStatement` HTML, NOT as parametric Graph Builder XML. The trade-off:

| Static SVG (renderers) | Parametric XML (Graph Builder) |
|------------------------|-------------------------------|
| One image per iteration (must regenerate per seed) | One XML, parameterized by `@Variable.var[X]` |
| Easier to author | More verbose to author |
| Doesn't update with student interaction | Can be interactive (drag points, etc.) |
| Good for static illustrations | Required if students manipulate the graph |

For most calculus questions where the graph is just for *illustration* (not student manipulation), either approach works. For interactive questions (graphing tools, draw-the-derivative, etc.), Graph Builder XML is required.

## Common pitfalls

1. **Don't escape `&` inside `@Variable.var[X]`** — it must be literal `@Variable.var[X]`, not `&#64;Variable.var[X]`.
2. **Coefficient order is lowest-degree first.** A common error is writing `a,b,c,d` for `ax³+bx²+cx+d` — actually it's `d,c,b,a`.
3. **Open vs closed points** matter for piecewise functions. Use `<displaystyle>open</displaystyle>` for endpoints not included in the domain (open circle), `<displaystyle>closed</displaystyle>` for endpoints that ARE included (filled circle).
4. **Domain bounds vs viewport bounds**: `<domain>` controls where a curve is drawn; `<cartesian><xmin>/<xmax>` control what part of the plane is visible. They're independent.
5. **Always set `ariaLabel`** — required for accessibility compliance. Describe what someone who can't see the graph should know.

## Quick-start checklist for adding a graph

1. Decide the shape: curve, parabola, line, points, or combination
2. Identify which numeric values vary by iteration → assign them to variable columns
3. Copy the closest reference file from `case_studies/`
4. Replace the shape elements with your needed shapes
5. Replace numeric literals with `@Variable.var[X]` references
6. Set viewport bounds (`<xmin>`/`<xmax>`/`<ymin>`/`<ymax>`) — usually variable-driven so the graph fits the data
7. Write a clear `ariaLabel` describing the visible result
8. Generate a UUID for `graphId` (anything random; just must be unique within the question)
9. Test by importing into QB Writer with one iteration first — verify it renders before adding more iterations
