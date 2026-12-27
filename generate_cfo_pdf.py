import os
from fpdf import FPDF

base_dir = os.path.dirname(os.path.abspath(__file__))
docs_dir = os.path.join(base_dir, "docs")
os.makedirs(docs_dir, exist_ok=True)
pdf_path = os.path.join(docs_dir, "cfo_recommendation_memo.pdf")

class MemoPDF(FPDF):
    def header(self):
        self.set_fill_color(15, 41, 74)
        self.rect(0, 0, 210, 24, 'F')
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 15)
        self.set_xy(12, 6)
        self.cell(0, 6, "EXECUTIVE MEMORANDUM | ZIPTTO NIGHT OWL", ln=True)
        self.set_font("Helvetica", "", 9.5)
        self.set_x(12)
        self.cell(0, 5, "Unit Economics, Post-Launch Performance & Free-Delivery Experiment Readout", ln=True)
        self.ln(8)

pdf = MemoPDF()
pdf.set_auto_page_break(auto=False)
pdf.add_page()
pdf.set_margins(12, 10, 12)

pdf.set_text_color(30, 41, 59)
pdf.set_font("Helvetica", "B", 9.5)
pdf.cell(22, 5, "TO:", 0, 0)
pdf.set_font("Helvetica", "", 9.5)
pdf.cell(85, 5, "Chief Financial Officer, Ziptto", 0, 0)
pdf.set_font("Helvetica", "B", 9.5)
pdf.cell(15, 5, "DATE:", 0, 0)
pdf.set_font("Helvetica", "", 9.5)
pdf.cell(0, 5, "December 26, 2026", 0, 1)

pdf.set_font("Helvetica", "B", 9.5)
pdf.cell(22, 5, "FROM:", 0, 0)
pdf.set_font("Helvetica", "", 9.5)
pdf.cell(85, 5, "Data Analyst Candidate (Round 2)", 0, 0)
pdf.set_font("Helvetica", "B", 9.5)
pdf.cell(22, 5, "WINDOW:", 0, 0)
pdf.set_font("Helvetica", "", 9.5)
pdf.cell(0, 5, "00:00 - 04:00 IST (Since 28 Sep 2026)", 0, 1)

pdf.set_draw_color(203, 213, 225)
pdf.line(12, pdf.get_y() + 2, 198, pdf.get_y() + 2)
pdf.ln(5)

def section_title(title):
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(15, 41, 74)
    pdf.cell(0, 6, title, ln=True)
    pdf.set_text_color(30, 41, 59)

section_title("1. Executive Decision: HOLD & RESTRUCTURE (Stop Blanket Free Delivery)")
pdf.set_fill_color(241, 245, 249)
pdf.set_font("Helvetica", "B", 9.5)
pdf.multi_cell(0, 5, "Verdict: Immediately discontinue flat free delivery on Night Owl orders and pause night dark-store operations in Hyderabad and Gurugram. While night demand is proven (13.73% order share; 58.29% repeat rate), orders lose -Rs. 35.73/order (vs. +Rs. 95.72 daytime), and free delivery erodes variable margin by -24.33%.", fill=True)
pdf.ln(3)

section_title("2. Three Core Pieces of Quantitative Evidence")
evidence = [
    ("Experiment Margin Dilution & Novelty Decay (M4): ",
     "Across 42,000 assigned users (balanced 50.2%/49.8% split; SRM p = 0.3389), free delivery lifted night order frequency by +13.59% (0.6035 vs. 0.5313 orders/user; 95% CI: [+0.0495, +0.0948], p = 4.32e-10) with no significant user conversion gain (+2.62%, p = 0.1175). However, variable contribution margin per user fell -24.33% (Rs. 25.57 vs. Rs. 33.79; p = 3.08e-31), and order lift decayed from +27.57% in Week 1 to +5.78% by Week 8."),
    ("Fixed Store Overhead & Lower Basket Size Drive Losses (M2): ",
     "Night orders carry a 14.1% lower AOV than daytime (Rs. 489.43 vs. Rs. 569.45), higher rider payouts, and Rs. 2,300/store/night fixed costs (including zero-order store-nights), producing -Rs. 35.73 contribution margin per night order."),
    ("City-Level Divergence - Tier-1 Near Break-Even vs. Tier-2 Burn (M3): ",
     "Bengaluru (-Rs. 10.55/order; Rs. 32.09M Net GMV) and Mumbai (-Rs. 20.92/order; Rs. 29.14M Net GMV) generate 64.4% of post-launch Net GMV and are near break-even. Hyderabad (-Rs. 74.83/order) and Gurugram (-Rs. 72.31/order) suffer severe fixed-cost under-utilization.")
]
for bold_lead, body in evidence:
    pdf.set_font("Helvetica", "B", 9.2)
    pdf.write(4.6, "- " + bold_lead)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.write(4.6, body + "\n")
    pdf.ln(1.5)

pdf.ln(1)
section_title("3. Key Financial & Operational Risks")
risks = [
    ("Subsidy Addiction: ", "Waiving delivery fees subsidizes existing repeat users (58.29% repeat rate) without expanding the active night user base."),
    ("Elevated Night Refund Leakage: ", "Night refund rate is 4.11% (2.5x higher than daytime's 1.65%) despite superior on-time delivery (78.83% vs. 67.31%), indicating late-night picking/stock accuracy issues."),
    ("Multi-Daypart Spillover: ", "Abruptly closing Tier-2 night stores requires clear app messaging to avoid hurting daytime retention.")
]
for bold_lead, body in risks:
    pdf.set_font("Helvetica", "B", 9.2)
    pdf.write(4.6, "- " + bold_lead)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.write(4.6, body + "\n")
    pdf.ln(1)

pdf.ln(1.5)
section_title("4. Immediate 30-Day Execution Roadmap")
actions = [
    ("1. Replace Flat Free Delivery with MOV Guardrail: ", "Gate free night delivery behind a Rs. 499 Minimum Order Value (above current Rs. 489.43 AOV) to restore margin dollars."),
    ("2. Consolidate Store Footprint: ", "Maintain night operations in Bengaluru and Mumbai; pause or consolidate low-density night stores in Hyderabad and Gurugram."),
    ("3. Cut Night Refund Leakage (<2.0% Target): ", "Enforce pre-midnight cold-chain and inventory audits to halve the 4.11% night refund rate.")
]
for bold_lead, body in actions:
    pdf.set_font("Helvetica", "B", 9.2)
    pdf.write(4.6, bold_lead)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.write(4.6, body + "\n")
    pdf.ln(1)

pdf.output(pdf_path)
print("Successfully generated 1-page CFO Memo PDF at:", pdf_path)
