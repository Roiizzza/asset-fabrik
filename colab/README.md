# Colab-Worker (TRELLIS ohne NVIDIA-API)

1. `colab/trellis_worker.ipynb` in Colab öffnen (Datei → Notebook hochladen, oder über GitHub-Reiter).
2. Laufzeit → Laufzeittyp ändern → T4 GPU.
3. Secret `GH_TOKEN` anlegen (fine-grained Token, nur dieses Repo, Contents: Read and write).
4. Zellen der Reihe nach starten. Die letzte Zelle läuft, bis man sie stoppt.

Das Notebook legt Rohmodelle als `inbox/<idee>__<n>.glb` ab. Die GitHub-Worker bevorzugen Ideen mit Rohmodell in `inbox/`
(auch bei NVIDIA-Ausfall), machen daraus fertige Assets und löschen die Rohmodelle danach.
