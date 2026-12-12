Eine Pruefer-KI hat sich dein 3D-Asset "{NAME}" aus vier Ansichten angesehen.

# Ergebnis der Pruefung
Score: {SCORE}/10. Sie sieht: {LOOKS_LIKE}
Korrekturen fuer dich (Geometrie):
{FEEDBACK}

# Spec
{SPEC}

# Dein bisheriges Skript
```python
{CODE}
```

Setze die Korrekturen gezielt um und behalte alles bei, was gut war. Gleiche Regeln wie zuvor: eine Funktion `build()`, nur die bereitgestellten Hilfsfunktionen (`box`, `cylinder`, `cone`, `sphere`, `torus`, `prism`, `mesh`, `bevel`, `smooth`, `assign`), Winkel in Grad, Meter, Z oben, Dreiecksbudget {BUDGET}, Zielgroesse {SIZE}. Keine Imports ausser math/random/colorsys/itertools. Materialnamen nur aus der Spec.

Antworte nur mit dem vollstaendigen, verbesserten Python-Codeblock.
