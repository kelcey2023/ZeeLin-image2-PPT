"""
Image prompts — modern editorial illustration style.

Produces clean geometric vector-art aesthetic — like NYT op-ed illustrations,
The Economist covers, Bauhaus posters, IBM Plex visual identity. Strict
three-color palette (black + cobalt blue + crimson red). NO traditional
Chinese painting elements, NO ink-wash, NO Hanfu, NO scholars, NO mountains,
NO clouds, NO pagodas.

Universal aesthetic — works for academic, corporate, classroom, government
contexts equally well.
"""
from __future__ import annotations

from typing import Optional


STYLE_PREFIX = """A minimalist modern editorial illustration, 16:9 widescreen ratio.
STYLE: Pure white background. Clean geometric vector-art aesthetic. Like a New York Times opinion-page illustration, The Economist cover art, Bauhaus poster, or IBM Plex visual identity. Flat 2D illustration with bold geometric shapes, sharp edges, and confident negative space. NOT photo-realistic. NOT 3D rendered. NO ink wash. NO traditional painting elements. NO Hanfu robes, NO ancient scholars, NO mountains, NO clouds, NO pagodas, NO calligraphy strokes.
COLORS: Strict three-color palette only — solid black for primary forms and silhouettes, deep cobalt blue (#1E40AF) for accent shapes and connection lines, single crimson red (#C8102E) for one focal highlight per image. No gradients, no shadows, no other colors.
QUALITY: Editorial-grade dignity. The image should look at home in Harvard Business Review, Nature, or a Tsinghua University research report — not in a cultural heritage publication.
STRICT RULES: NO TEXT, NO WORDS, NO LETTERS, NO Chinese characters anywhere in the image. Pure visual metaphor only.
"""


def build_cover_prompt(title: str, subtitle: str = "") -> str:
    metaphor = (
        "Two abstract geometric figures facing each other across a vertical "
        "divide: on the left, a clean solid-black silhouette of a generic "
        "human profile (head and shoulders). On the right, a stylized AI "
        "form made of cobalt-blue connected nodes and lines, forming a "
        "polygonal head-shape. Between them, a single thin crimson-red "
        "vertical line. Around them in negative space, a few floating "
        "geometric shapes (small circles, squares, dots) connected by fine "
        "blue dotted lines, suggesting data flow. The composition is "
        "balanced, dignified, editorial."
    )
    return f"""{STYLE_PREFIX}
SUBJECT: {metaphor}
This image evokes the central theme: human and AI as separate but interconnected entities.
COMPOSITION: The visual occupies the right two-thirds of the frame. The LEFT THIRD must be mostly empty white space — slide title text overlays there. Generous breathing room throughout."""


def build_chapter_prompt(chapter_num: int, chapter_title: str, blurb: str = "") -> str:
    title_lower = chapter_title.lower()
    if "理论" in chapter_title or "基座" in chapter_title or "结构" in chapter_title:
        metaphor = (
            "An abstract layered architectural diagram: four horizontal "
            "rectangular bars stacked vertically, each progressively wider "
            "toward the bottom (forming a stepped pyramid). The bars are "
            "rendered as flat black shapes with thin cobalt-blue connecting "
            "lines between layers. A single small crimson-red dot sits at "
            "the apex. Around the structure, fine blue dotted-line "
            "annotations float in white space, suggesting blueprint markings."
        )
    elif "训练" in chapter_title:
        metaphor = (
            "A central black geometric brain-shape (composed of interconnected "
            "polygonal facets) being assembled from smaller black geometric "
            "fragments that float in from the surrounding white space. Fine "
            "cobalt-blue lines trace the assembly paths. A single crimson "
            "spark marks the moment of activation at the brain's center. "
            "Like a technical diagram of construction-in-progress."
        )
    elif "微调" in chapter_title:
        metaphor = (
            "A black silhouette of a precision dial or tuning knob at center, "
            "with fine cobalt-blue calibration tick-marks radiating outward "
            "in a semicircle. From the dial, thin lines extend to small "
            "geometric data-symbols. A single crimson indicator-dot marks "
            "the optimal calibration point. Clean, surgical, instrumental."
        )
    elif "推理" in chapter_title or "效率" in chapter_title:
        metaphor = (
            "A bold black arrow-shape thrusting diagonally from lower-left "
            "to upper-right, composed of layered geometric fragments. Behind "
            "it, fine cobalt-blue speed-lines and motion-streaks suggest "
            "rapid acceleration. A small crimson burst-shape at the arrow's "
            "tip marks the breakthrough moment. Editorial illustration of "
            "velocity and breakthrough."
        )
    elif "自进化" in chapter_title or "框架" in chapter_title:
        metaphor = (
            "A circular black ring at center, formed by an arrow chasing its "
            "own tail (a clean geometric ouroboros — NOT a snake, just an "
            "abstract circular arrow). Inside the ring, smaller concentric "
            "rings nest infinitely. Cobalt-blue connection nodes punctuate "
            "the ring's circumference. A single crimson dot at the top of "
            "the outer ring marks the iteration point. Recursive, "
            "self-referential, geometric."
        )
    elif "行业" in chapter_title or "应用" in chapter_title or "组织" in chapter_title:
        metaphor = (
            "An organizational pyramid-chart on the left side of the frame "
            "(traditional triangular hierarchy with multiple rows of small "
            "human-figure icons in solid black), partially dissolving on the "
            "right side into a single large isolated black human figure "
            "standing alone. Between them, the dissolution is rendered as "
            "small floating geometric particles in cobalt blue. A single "
            "crimson highlight marks the lone figure. Striking before/after "
            "contrast."
        )
    elif "极致" in chapter_title or "内容" in chapter_title or "美学" in chapter_title:
        metaphor = (
            "A bold black geometric eye-shape (almond-form, abstract) at "
            "center. The iris is a tight cobalt-blue concentric-circle "
            "pattern. The pupil is a single crimson dot. Around the eye in "
            "negative space, small geometric shapes (circles, triangles, "
            "squares) drift like floating attention-fragments. Iconic, "
            "concentrated, magazine-cover quality."
        )
    elif "境界" in chapter_title or "agi" in title_lower or "未来" in chapter_title:
        metaphor = (
            "Six ascending rectangular black blocks forming a stepped "
            "staircase from lower-left to upper-right. On each successive "
            "step, an abstract geometric figure grows progressively more "
            "complex (starting as a single dot, ending as an intricate "
            "node-network). Fine cobalt-blue connection lines link the "
            "stages. At the top step, a single crimson glow marks the "
            "summit. Linear progression, evolutionary."
        )
    else:
        metaphor = (
            "A bold abstract geometric composition: a single large black "
            "transformative shape at center (could be a folding plane, a "
            "splitting form, or a connecting bridge), with cobalt-blue "
            "connection lines emanating outward and a single crimson "
            "highlight anchoring one corner. Editorial dignity."
        )

    return f"""{STYLE_PREFIX}
SUBJECT: CHAPTER DIVIDER illustration for chapter {chapter_num}.
{metaphor}
COMPOSITION: Visual element occupies the right two-thirds. The LEFT THIRD must be mostly empty white space — chapter number and title text overlay there. Do not place the main subject on the left."""


def build_concept_prompt(concept_name: str, formula: str = "", description: str = "") -> str:
    name_lower = concept_name.lower()
    if "隔离" in concept_name or "分离" in concept_name:
        metaphor = (
            "Two solid-black silhouette figures back-to-back, drifting apart "
            "horizontally. Between them, a widening gap of white space "
            "crossed only by a few fine cobalt-blue thread-lines that grow "
            "thinner with distance, eventually breaking. A single crimson "
            "dot floats in the void between them. Composition is symmetrical, "
            "dignified, narrative."
        )
    elif "公司" in concept_name or "组织" in concept_name or "超级" in concept_name:
        metaphor = (
            "A single oversized solid-black human silhouette at center, "
            "surrounded by a circular orbital arrangement of smaller "
            "cobalt-blue geometric figures (small abstract robot-icons) "
            "connected to the central figure by thin radial lines — like "
            "satellites around a planet. A single crimson highlight on the "
            "central figure's outline. Power and orchestration."
        )
    elif "检验" in concept_name or "生成" in concept_name:
        metaphor = (
            "A massive cascade of small geometric tokens (circles, squares, "
            "triangles in solid black and cobalt blue) flowing diagonally "
            "across the frame from upper-left to lower-right, like a waterfall "
            "of generated content. At the bottom of the cascade, a single "
            "outlined magnifying-lens shape (clean geometric circle with "
            "handle) examines ONE token, which glows with a crimson highlight. "
            "Scale contrast: thousands flow past, one is examined."
        )
    elif "现实" in concept_name or "版本" in concept_name or "认知" in concept_name:
        metaphor = (
            "A single beam of light (rendered as a thin black wedge-shape) "
            "entering a geometric prism (cobalt-blue triangular outline) and "
            "splitting into multiple divergent beams of varying densities. "
            "Each beam terminates at a small black silhouette of a viewer-"
            "figure, each receiving a different version. A single crimson "
            "dot marks the prism's center. Refractive, fragmentary."
        )
    elif "意图" in concept_name or "建筑师" in concept_name:
        metaphor = (
            "A solitary solid-black silhouette of a person standing at a "
            "tilted drafting-table viewed from the side. From the table's "
            "surface, fine cobalt-blue circuit-lines and architectural "
            "blueprints rise into the air, assembling above into a vast "
            "floating geometric structure (like a pavilion-form, but "
            "abstract and modular). The figure's hand holds a small crimson "
            "stylus. Conceptual: human draws meaning, AI gives form."
        )
    elif "公式" in concept_name or "价值" in concept_name:
        metaphor = (
            "A clean geometric balance-scale (rendered as a solid-black "
            "triangular fulcrum with a horizontal beam balancing two "
            "rectangular pans). The left pan is small and holds a tiny "
            "geometric crystal-shape. The right pan is much larger and "
            "holds an oversized cobalt-blue megaphone-form. The scale tips "
            "dramatically toward the right. A single crimson dot at the "
            "fulcrum point. Visualizes weighted inequality."
        )
    else:
        metaphor = (
            "A single bold abstract geometric shape that visually represents "
            "the concept — could be a key, bridge, fold, gear-system, or "
            "merging-form. Solid black with cobalt-blue accent lines and "
            "a single crimson focal point. Centered composition, generous "
            "white space. Iconic and instantly readable."
        )

    return f"""{STYLE_PREFIX}
SUBJECT: ORIGINAL CONCEPT illustration (most visually striking page in the deck).
Concept: {concept_name}.
{metaphor}
COMPOSITION: The visual centers in the right half of the frame. The LEFT 40% must be mostly empty white space — concept title, formula, and description text overlay there. Generous breathing room."""


def build_closing_prompt() -> str:
    return f"""{STYLE_PREFIX}
SUBJECT: A closing illustration. A clean geometric path — rendered as a series of small black dots and dashes curving gently from lower-left to upper-right across the frame. At the end of the path (upper-right area), a single bold crimson circle marks the destination. Along the path, a few cobalt-blue connecting lines suggest stages or milestones. A small black figure-silhouette stands at the path's beginning. Aspirational, forward-looking, calm.
COMPOSITION: Substantial empty white space at the center where text overlays. Visual elements concentrated at the corners and along the diagonal."""


def build_prompt_for_spec(spec) -> Optional[str]:
    from im2ppt.templates.tsinghua_academic.schema import LayoutKind
    if spec.kind == LayoutKind.COVER:
        return build_cover_prompt(spec.title, spec.subtitle)
    if spec.kind == LayoutKind.CHAPTER:
        return build_chapter_prompt(spec.section_number, spec.title, spec.subtitle)
    if spec.kind == LayoutKind.CONCEPT:
        return build_concept_prompt(spec.title,
                                    spec.data.get("formula", ""),
                                    spec.data.get("description", ""))
    if spec.kind == LayoutKind.CLOSING:
        return build_closing_prompt()
    return None
