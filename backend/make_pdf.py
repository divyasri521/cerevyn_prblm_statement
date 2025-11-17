from reportlab.pdfgen import canvas
c = canvas.Canvas('test_doc.pdf')
c.drawString(100,750,'Hello from Cerevyn test document.')
c.drawString(100,730,'This is a one-line test.')
c.save()
