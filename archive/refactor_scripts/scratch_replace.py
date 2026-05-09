import sys

def process_file():
    with open('/Users/emir/Desktop/python /christoffer_gui.py', 'r') as f:
        content = f.read()

    # We will use string replacements to update the code
    # 1. Presets
    content = content.replace(
        '["-(1 - 2*G*M/r)", "1/(1 - 2*G*M/r)", "r**2", "r**2 * sin(theta)**2"]',
        '["-(1 - 2*M/r)", "1/(1 - 2*M/r)", "r**2", "r**2 * sin(theta)**2"]'
    )
    content = content.replace(
        'self.txt_koordinat.setText("t, r, theta, phi")\n            self.matris_olustur()\n            self._fill_matrix(["-(1 - Lambda*r**2/3)", "1/(1 - Lambda*r**2/3)", "r**2", "r**2 * sin(theta)**2"])',
        'self.txt_koordinat.setText("t, x, y, z")\n            self.matris_olustur()\n            self._fill_matrix(["-1", "exp(2*H*t)", "exp(2*H*t)", "exp(2*H*t)"])'
    )

    with open('/Users/emir/Desktop/python /christoffer_gui.py', 'w') as f:
        f.write(content)

process_file()
