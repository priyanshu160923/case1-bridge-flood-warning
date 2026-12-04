"""Build Case1_Design_Pack.pdf and Case1_Presentation.pptx from simulation outputs."""

from src.build_pdf import build_design_pack
from src.build_pptx import build_presentation


def main():
    pdf_path = build_design_pack()
    pptx_path = build_presentation()
    print("Generated PDF:", pdf_path)
    print("Generated PPTX:", pptx_path)


if __name__ == "__main__":
    main()
