"""photo_table.json -> a workbook for people: what to photograph, and where the sources disagree.   python3 photo_xlsx.py out.xlsx"""
import sys,json
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
D=json.load(open('/home/claude/v11/data/photo_table.json'));W=Workbook();s=W.active;s.title='Фото'
def sheet(s,H,R,link,w):
    s.append(H)
    for r in R:s.append(r)
    for c in s[1]:c.font=Font(bold=True);c.alignment=Alignment(wrap_text=True,vertical='top');c.fill=PatternFill('solid',fgColor='E8EEE9')
    for row in s.iter_rows(min_row=2):
        for c in row:c.alignment=Alignment(wrap_text=True,vertical='top')
        c=row[link];c.hyperlink=c.value;c.value='карта';c.font=Font(color='1F5FBF',underline='single')
    for k,v in zip('ABCDEFGHIJKLMN',w):s.column_dimensions[k].width=v
    s.freeze_panes='A2';s.auto_filter.ref=f'A1:{chr(64+len(H))}{len(R)+1}'
sheet(s,['№','Адрес или ориентир','Что это','Какие ракурсы нужны','Точка','Заметность','Что неизвестно','Улица','Видно на открытых фото','Статус','X в игре','Z в игре'],
 [[r['n'],r['address'],r['what'],r['views'],r['link'],r['stars'],r['unknown'],r['group'],r['open'],'нужно фото',r['x'],r['z']] for r in D['rows']],4,[5,26,30,34,8,11,32,22,14,13,9,9])
v=DataValidation(type='list',formula1='"нужно фото,прислано,сделано"',allow_blank=True);s.add_data_validation(v);v.add(f'J2:J{len(D["rows"])+1}')
t=W.create_sheet('Источники расходятся')
sheet(t,['Вид','Адрес','Вопрос','Официальная модель','Съёмка 2026 года','Точка','Что сейчас в игре','Ответ','X в игре','Z в игре'],
 [[c['type'],c['address'],c['ask'],c['one'],c['two'],c['link'],c['took'],None,c['x'],c['z']] for c in D['conflicts']],5,[22,26,28,34,34,8,26,20,9,9])
W.save(sys.argv[1]);print(len(D['rows']),len(D['conflicts']))
