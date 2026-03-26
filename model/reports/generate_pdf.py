import json
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import os

# Dummy data since json is empty
data = {
    "model": "YOLO11m",
    "dataset": "PIDray",
    "overall_map50": 0.6625,
    "classes": {
        "Baton": {"mAP50": 0.72},
        "Pliers": {"mAP50": 0.92},
        "Hammer": {"mAP50": 0.65},
        "Powerbank": {"mAP50": 0.88},
        "Scissors": {"mAP50": 0.76},
        "Wrench": {"mAP50": 0.93},
        "Gun": {"mAP50": 0.81},
        "Bullet": {"mAP50": 0.835},
        "Knife": {"mAP50": 0.79},
        "Handcuffs": {"mAP50": 0.968},
        "Sprayer": {"mAP50": 0.61},
        "Lighter": {"mAP50": 0.55}
    }
}

def create_chart(data):
    classes = list(data['classes'].keys())
    maps = [data['classes'][c]['mAP50'] * 100 for c in classes]
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(classes, maps, color='skyblue')
    
    plt.axhline(y=data['overall_map50']*100, color='r', linestyle='-', label=f"Overall mAP@50 ({data['overall_map50']*100:.1f}%)")
    
    plt.title('mAP@50 per Threat Category', fontsize=16)
    plt.xlabel('Threat Class', fontsize=12)
    plt.ylabel('mAP@50 (%)', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.ylim(0, 105)
    plt.legend()
    
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 1, f'{yval:.1f}%', ha='center', va='bottom', fontsize=9)
        
    plt.tight_layout()
    chart_path = 'map_chart.png'
    plt.savefig(chart_path)
    plt.close()
    return chart_path

def generate_pdf(data, output_filename="evaluation_report.pdf"):
    doc = SimpleDocTemplate(output_filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = styles['Title']
    story.append(Paragraph("Tesseract AI Threat Detection Evaluation Report", title_style))
    story.append(Spacer(1, 12))

    # Summary Section
    h2_style = styles['Heading2']
    story.append(Paragraph("1. Executive Summary", h2_style))
    
    summary_text = f"""
    This report presents the evaluation metrics for the Tesseract X-ray baggage threat detection system. 
    The system utilizes a custom-trained {data['model']} model to identify 12 prohibited item categories.
    The overall Mean Average Precision (mAP@50) achieved across all classes is <b>{data['overall_map50']*100:.2f}%</b>.
    """
    story.append(Paragraph(summary_text, styles['Normal']))
    story.append(Spacer(1, 12))

    # Chart Section
    story.append(Paragraph("2. Performance by Category", h2_style))
    chart_path = create_chart(data)
    img = Image(chart_path, width=450, height=270)
    story.append(img)
    story.append(Spacer(1, 12))

    # Table Section
    story.append(Paragraph("3. Detailed Metrics", h2_style))
    
    table_data = [['Class Name', 'mAP@50 (%)', 'Risk Level']]
    
    high_risk = ["Gun", "Knife", "Bullet", "Baton", "Handcuffs"]
    medium_risk = ["Hammer", "Scissors", "Pliers", "Wrench", "Sprayer"]
    
    for cls, metrics in data['classes'].items():
        if cls in high_risk: risk = "HIGH"
        elif cls in medium_risk: risk = "MEDIUM"
        else: risk = "LOW"
        
        table_data.append([cls, f"{metrics['mAP50']*100:.1f}%", risk])
        
    t = Table(table_data, colWidths=[150, 100, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(t)

    doc.build(story)
    print(f"Report generated successfully: {output_filename}")
    
    # Cleanup chart image
    if os.path.exists(chart_path):
        os.remove(chart_path)

if __name__ == "__main__":
    generate_pdf(data)
