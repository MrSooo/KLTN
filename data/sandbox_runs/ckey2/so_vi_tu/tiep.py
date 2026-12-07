# Chỉ chạy file này, không mở, không sửa:  c:/Users/TusPC/Documents/kltn/.venv/Scripts/python.exe tiep.py moi   |   c:/Users/TusPC/Documents/kltn/.venv/Scripts/python.exe tiep.py ghi NNN
import os, sys
os.environ['KLTN_TAP_CON'] = 'lldnn'
os.environ['KLTN_LLM_RUN'] = 'ckey2'
sys.path.insert(0, 'C:\\Users\\TusPC\\Documents\\kltn\\src')
import predicate_registry
predicate_registry.tiep_entry(__file__, sys.argv[1:])
