import json
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from datetime import datetime

loadedPersonell = []
loadedInformation = []

def JSON_import(filepath):
    with open(filepath, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data

def JSON_export(data, filepath):
    with open(filepath, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

def PDF_generator(person):
    
    if 'arbeid' in person and person['arbeid']:
        dates = []
        for work in person['arbeid']:
            dates.append(datetime.fromisoformat(work['periodeFra']))
            dates.append(datetime.fromisoformat(work['periodeTil']))
        
        earliest = min(dates)
        latest = max(dates)
        
        base_filename = f"{person['name']}_{person['lastName']}_{earliest.month}-{latest.month}_{latest.year}"
    else:
        base_filename = f"{person['name']}_{person['lastName']}_lønnslipp"
    
    filename = base_filename + ".pdf"
    counter = 1

    while os.path.exists("slips/"+filename):
        filename = f"{base_filename}_{counter}.pdf"
        counter += 1

    c = canvas.Canvas("slips/"+filename, pagesize=A4)
    width, height = A4
    
    # Start from top
    y = height - 2*cm
    
    # Header
    c.setFont("Helvetica-Bold", 12)
    c.drawString(2*cm, y, "Arbeidsgiver: Bergen Parkour - 923 132 228")
    y -= 1*cm
    
    # Personal info
    c.setFont("Helvetica", 11)
    c.drawString(2*cm, y, f"Lønnsmottaker: {person['name']} {person['lastName']}")
    y -= 0.6*cm
    
    c.drawString(2*cm, y, f"Fødselsdato: {person['dateOfBirth']}")
    y -= 0.6*cm
    
    c.drawString(2*cm, y, f"Utbetalingsdato: {person.get('datoUtbetalt', '')}")
    y -= 0.6*cm
    
    c.drawString(2*cm, y, f"Betalt til konto: {person['konto']}")
    y -= 1.5*cm
    
    # Work entries table
    if 'arbeid' in person and person['arbeid']:
        c.setFont("Helvetica-Bold", 10)
        y -= 0.7*cm
        
        c.setFont("Helvetica", 10)
        for work in person['arbeid']:
            # Format dates
            fra = datetime.fromisoformat(work['periodeFra']).strftime('%d.%m')
            til = datetime.fromisoformat(work['periodeTil']).strftime('%d.%m.%Y')
            
            # Work description
            desc = f"{work['rolle']}, {work['sted']}, {fra}-{til}"
            c.drawString(2*cm, y, desc)
            
            # Hours x rate
            calc = f"{work['timer']}t x {work['sats']}kr"
            c.drawString(11*cm, y, calc)
            
            # Total
            total = int(work['timer'] * work['sats'])
            c.drawString(16*cm, y, str(total))
            y -= 0.5*cm
    
    y -= 1*cm

    c.drawString(2*cm, y, "________________________________________________________________________________")

    y -= 1*cm
    
    # Payment totals
    c.setFont("Helvetica-Bold", 11)
    brutto_dag = person.get('bruttoLonnDag', 0)
    skatt_dag = person.get('skattDag', 0)
    netto_dag = brutto_dag - skatt_dag
    
    c.drawString(11*cm, y, "Total:")
    c.drawString(16*cm, y, f"{brutto_dag} kr")
    y -= 0.6*cm
    
    c.drawString(11*cm, y, "Skattetrekk:")
    c.drawString(16*cm, y, f"{skatt_dag} kr")
    y -= 0.6*cm
    
    c.drawString(11*cm, y, "Utbetalt:")
    c.drawString(16*cm, y, f"{netto_dag} kr")
    y -= 1*cm
    
    c.setFont("Helvetica", 10)
    c.drawString(2*cm, y, "________________________________________________________________________________")
    c.setFont("Helvetica-Bold", 11)
    y -= 1*cm

    # Year totals
    c.drawString(2*cm, y, "Hittil i år:")
    
    brutto_ar = person.get('bruttoLonnAr', 0) + brutto_dag
    skatt_ar = person.get('skattAr', 0) + skatt_dag
    netto_ar = brutto_ar - skatt_ar
    
    c.drawString(11*cm, y, "Total:")
    c.drawString(16*cm, y, f"{brutto_ar} kr")
    y -= 0.6*cm
    
    c.drawString(11*cm, y, "Skattetrekk:")
    c.drawString(16*cm, y, f"{skatt_ar} kr")
    y -= 0.6*cm
    
    c.drawString(11*cm, y, "Utbetalt:")
    c.drawString(16*cm, y, f"{netto_ar} kr")
    
    # Save PDF
    c.save()
    print(f"PDF generated: {filename}")