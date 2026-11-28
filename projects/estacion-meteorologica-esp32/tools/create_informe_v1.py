from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"C:\Users\david\Desktop\MASTER\_Advanced Computer Structures\Portafolio-Master-Advanced-Computer-Structures\projects\estacion-meteorologica-esp32")
OUT = ROOT / "docs" / "informe" / "Informe_Semana_2_v1.docx"
EVIDENCE = ROOT / "docs" / "informe" / "evidencias" / "wokwi-evidencia-monitor-serial-recortada.png"

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.7)
sec.bottom_margin = Inches(0.7)
sec.left_margin = Inches(0.8)
sec.right_margin = Inches(0.8)
doc.styles["Normal"].font.name = "Aptos"
doc.styles["Normal"].font.size = Pt(10.5)
doc.styles["Heading 1"].font.color.rgb = RGBColor(23, 50, 77)
doc.styles["Heading 2"].font.color.rgb = RGBColor(30, 105, 120)

def shade(cell, fill="D9EAF7"):
    props = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    props.append(shd)

def add_table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, value in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = value
        shade(c)
        for run in c.paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    doc.add_paragraph()

def add_code(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if "thingSpeakApiKey" in line:
            line = 'const char* thingSpeakApiKey = "REEMPLAZAR_API_KEY";'
        if "supabaseApiKey" in line:
            line = 'const char* supabaseApiKey = "REEMPLAZAR_SUPABASE_ANON_KEY";'
        p = doc.add_paragraph(style="No Spacing")
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line or " ")
        r.font.name = "Consolas"
        r.font.size = Pt(7.5)

p = doc.add_heading("CSE6012 — Advanced Computer Structures", 0)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph("Asignación 1 — Perfil del caso de estudio")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].bold = True
for text in [
    "Estudiante: Juan David Cortes Cortes",
    "Fecha: 28 de noviembre de 2026",
    "Proyecto: Estación meteorológica IoT con ESP32 y DHT22",
    "Versión 1 — Wokwi, ESP32, DHT22 y ThingSpeak validados; Supabase pospuesto",
]:
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("1. Descripción breve del proyecto", level=1)
doc.add_paragraph("El proyecto implementa una estación meteorológica IoT que captura temperatura y humedad mediante un ESP32 y un sensor DHT22. La solución se simula en Wokwi Online y publica las mediciones en ThingSpeak.")
doc.add_heading("Objetivo", level=2)
doc.add_paragraph("Capturar, visualizar y documentar mediciones de temperatura y humedad en un flujo reproducible, sin depender de hardware físico.")
doc.add_heading("Tecnologías", level=2)
doc.add_paragraph("ESP32, DHT22, Wokwi Online, Wi-Fi Wokwi-GUEST, ThingSpeak, Arduino C++ y draw.io.")

doc.add_heading("2. Arquitectura", level=1)
doc.add_paragraph("Flujo principal: DHT22 → ESP32 → Wi-Fi → ThingSpeak. Wokwi ejecuta el firmware y reproduce el circuito. Supabase queda como fase posterior.")
add_table(["Componente", "Responsabilidad"], [
    ["DHT22", "Medir temperatura y humedad"],
    ["ESP32", "Leer el sensor y publicar datos"],
    ["Wokwi Online", "Simular circuito y firmware"],
    ["ThingSpeak", "Recibir y visualizar field1 y field2"],
    ["Supabase", "Persistencia futura, pospuesta en esta versión"],
])
doc.add_paragraph("Diagrama editable: docs/arquitectura/arquitectura.drawio")

doc.add_heading("3. Simulación en Wokwi", level=1)
doc.add_paragraph("Proyecto público: https://wokwi.com/projects/481969178598931457")
doc.add_paragraph("La simulación conectó el ESP32 a Wokwi-GUEST y el DHT22 entregó 24.00 °C y 55.00 %. ThingSpeak respondió HTTP 200 y aceptó las lecturas.")
if EVIDENCE.exists():
    doc.add_picture(str(EVIDENCE), width=Inches(5.6))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph("Figura 1. Circuito ESP32–DHT22 y monitor serial en Wokwi.")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("4. Código fuente", level=1)
doc.add_paragraph("El código se conserva sin API keys reales. Las credenciales deben configurarse únicamente durante la validación y nunca versionarse.")
doc.add_heading("sketch.ino", level=2)
add_code(ROOT / "sketch.ino")
doc.add_heading("diagram.json", level=2)
add_code(ROOT / "diagram.json")
doc.add_heading("libraries.txt", level=2)
add_code(ROOT / "libraries.txt")

doc.add_heading("5. ThingSpeak", level=1)
doc.add_paragraph("ThingSpeak recibió las lecturas mediante field1 = Temperatura y field2 = Humeda. La evidencia de Wokwi muestra respuestas HTTP 200 y lecturas aceptadas.")
doc.add_paragraph("Pendiente para cierre: incluir URL pública del canal y captura de gráficos con mínimo 10 mediciones.")

doc.add_heading("6. Supabase — fase posterior", level=1)
doc.add_paragraph("La persistencia en Supabase queda fuera del alcance de esta primera versión. El endpoint identificado para una fase posterior es https://dkkvlkgzpopfqcojtzgw.supabase.co/rest/v1/BIUEstacionMetrodologicaSupabase. No se incluyen credenciales.")

doc.add_heading("7. Prueba de integración", level=1)
add_table(["Prueba", "Estado"], [
    ["Lectura DHT22 en Wokwi", "Validada"],
    ["Conexión Wi-Fi", "Validada"],
    ["Publicación ThingSpeak", "Validada con HTTP 200"],
    ["Persistencia Supabase", "Pospuesta"],
    ["10 mediciones documentadas", "Pendiente"],
])

doc.add_heading("8. Conclusiones", level=1)
doc.add_paragraph("La primera versión valida el circuito ESP32 + DHT22, la ejecución reproducible en Wokwi y la publicación en ThingSpeak. La arquitectura y el flujo de trabajo quedaron documentados. Supabase se reserva para una fase posterior y no bloquea esta entrega inicial.")

doc.add_heading("9. Matriz de evidencias", level=1)
add_table(["Requisito", "Estado"], [
    ["Portada y descripción", "Completo"],
    ["Arquitectura draw.io", "Completo"],
    ["Circuito y monitor serial Wokwi", "Completo"],
    ["Código fuente sin secretos", "Completo"],
    ["ThingSpeak con 10 mediciones", "Pendiente de evidencia final"],
    ["Supabase", "Pospuesto"],
    ["Conclusiones", "Completo en versión 1"],
])

doc.save(OUT)
print(OUT)

