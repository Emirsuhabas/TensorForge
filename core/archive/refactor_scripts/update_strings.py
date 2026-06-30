import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# Fix 1: Invariants output text formatting
# Add Pontryagin to invariants_text as well
pontryagin_old = """
            if pontryagin_text:
                raw_sonuclar['pontryagin'] = pontryagin_text
                sonuclar['pontryagin'] = self.latex_to_pixmap(pontryagin_text)
            else:
                raw_sonuclar['pontryagin'] = "Chern-Pontryagin n=4 boyut için geçerlidir."
                sonuclar['pontryagin'] = "Chern-Pontryagin n=4 boyut için geçerlidir."
"""

pontryagin_new = """
            if pontryagin_text:
                raw_sonuclar['pontryagin'] = pontryagin_text
                sonuclar['pontryagin'] = self.latex_to_pixmap(pontryagin_text)
                invariants_text += f"Chern-Pontryagin: $P = {sp.latex(pontryagin)}$ \\\\\\\\\n"
            else:
                raw_sonuclar['pontryagin'] = f"Chern-Pontryagin scalar is defined only for 4-dimensional manifolds. Current dimension: {n}."
                sonuclar['pontryagin'] = f"Chern-Pontryagin scalar is defined only for 4-dimensional manifolds. Current dimension: {n}."
                invariants_text += f"Chern-Pontryagin: Sadece n=4 için geçerlidir (Mevcut n={n}) \\\\\\\\\n"
                
            # Re-update invariants to include Pontryagin
            raw_sonuclar['invariants'] = invariants_text
            sonuclar['invariants'] = self.latex_to_pixmap(invariants_text)
"""
code = code.replace(pontryagin_old.strip('\n'), pontryagin_new.strip('\n'))

# Fix 2: Torsion
# If Torsion is completely zero, output "Torsion invariant = 0".
torsion_old = """
            if self.module_mode == 2 and self.connection_str:
"""
torsion_new = """
            if self.module_mode == 2 and self.connection_str:
"""
# Actually, Torsion calculation logic starts with `if self.module_mode == 2`. Let's see how torsion_text is populated.
# I will just regex replace the 'if not torsion_text:' block.
torsion_fallback_old = """
            if not torsion_text:
                raw_sonuclar['torsion'] = "Uygulanamaz (Torsion aktif değil veya sıfır)."
                sonuclar['torsion'] = "Uygulanamaz (Torsion aktif değil veya sıfır)."
            else:
                raw_sonuclar['torsion'] = torsion_text
                sonuclar['torsion'] = self.latex_to_pixmap(torsion_text)
"""
torsion_fallback_new = """
            if not torsion_text:
                raw_sonuclar['torsion'] = "Torsion invariant = 0"
                sonuclar['torsion'] = "Torsion invariant = 0"
            else:
                raw_sonuclar['torsion'] = torsion_text
                sonuclar['torsion'] = self.latex_to_pixmap(torsion_text)
"""
code = code.replace(torsion_fallback_old.strip('\n'), torsion_fallback_new.strip('\n'))

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Strings Refactoring completed successfully.")
