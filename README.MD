F-Secure → Proton Pass Converter

Tämä repo sisältää Python-pohjaisen työkalun, joka muuntaa F-Secure ID Protection / KEY -salasanojen ja luottokorttien eksportit Proton Pass -yhteensopivaan muotoon.

Työkalu ratkaisee  käytännön ongelman:
	•   F-Securen FSK export ei ole suoraan yhteensopiva Proton Passin kanssa

Tämä konvertteri tuottaa:
	•	passwords_proton.csv → Generic CSV import Proton Passiin
	•	creditcards_proton.csv → Natiivin luottokortti-itemin Proton-import (JSON blob)

Molemmat toimivat suoraan Proton Pass -importissa.

⸻

⸻

🧪 Esimerkkikäyttö

python3 fsk2proton.py <nimi>.fsk

Tuotos:

passwords_proton.csv


creditcards_proton.csv






⸻


📄 Lisenssi

MIT

⸻
