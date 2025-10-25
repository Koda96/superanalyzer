# SuperAnalyzer - SHRANZ/HARD TECHNO Ultra-Fino

Sistema de análisis visual con colores para Windows que analiza música electrónica y genera hot cues ultra-precisos para Rekordbox.

## 🎵 Características

- **Análisis Ultra-Fino**: Separación de frecuencias (sub-bass, kick, bass, mids, highs)
- **Detección de Kicks Distorsionados**: Típico del género SHRANZ
- **Análisis Armónico**: Tonnetz y chroma
- **Detección de Groove Pockets**: Patrones hipnóticos característicos
- **Clasificación de Vocales**: Aislados, con kick, atmosféricos
- **Detección de Drops**: Hard Drop, Main Drop, Energy Drop, Groove Drop
- **Score de Confianza**: Para cada hot cue (55%-98%)

## 🚀 Uso Rápido (Plug & Play)

### Método 1: Drag & Drop
1. Arrastra tu archivo FLAC sobre `QUICK_START_REKORDBOX.bat`
2. Observa el análisis en colores (20-45 segundos)
3. Revisa la carpeta `analyzed_tracks/`
4. Importa el archivo `.rekordbox.xml` en Rekordbox

### Método 2: Terminal
```bash
# Analizar un track
python analyze_for_rekordbox.py "tu_track.flac"

# Analizar carpeta completa
python analyze_for_rekordbox.py "C:\Music"

# Analizar con subcarpetas
python analyze_for_rekordbox.py "C:\Music" --recursive
```

## 📁 Archivos Generados

En la carpeta `analyzed_tracks/` encontrarás:
- `.analysis.json` - Datos completos del análisis
- `.rekordbox.xml` - Archivo para importar en Rekordbox
- `.rekordbox_tiempos.txt` - Tiempos legibles con scores de confianza

## 🎯 Tipos de Drops Detectados

- **Hard Drop**: Kicks brutales >0.75, energía máxima
- **Main Drop**: Drop principal, energía perfecta
- **Energy Drop**: Bueno para transiciones
- **Groove Drop**: Suave pero efectivo

## 🎤 Vocales Detectados

- **Vocal Break**: A capella (perfecto para mix in/out)
- **Vocal Hook**: Con kick detrás (energía vocal)
- **Atmos Vocal**: Atmosférico/background

## ⚙️ Configuración

Edita `config.py` para personalizar:
- `BPM_START` - Tu BPM típico
- `DROP_ENERGY_THRESHOLD` - Sensibilidad de drops (más bajo = más sensible)
- `LOOP_LENGTH_DROP` - Longitud de loops

## 📊 Scores de Confianza

- **>85%**: Altamente confiables
- **60-85%**: Pueden necesitar revisión
- **<60%**: Revisar manualmente

## 🛠️ Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/tu-usuario/superanalyzer.git
cd superanalyzer
```

2. Instala las dependencias:
```bash
pip install -r requirements.txt
```

3. ¡Listo para usar!

## 📋 Requisitos

- Python 3.8+
- Windows (optimizado para Windows)
- Rekordbox (para importar los hot cues)

## 📦 Dependencias

- librosa >= 0.10.0
- numpy >= 1.24.0
- scipy >= 1.10.0
- soundfile >= 0.12.0
- matplotlib >= 3.7.0
- pydub >= 0.25.0
- colorama >= 0.4.6

## 🎨 Colores del Análisis

- **Verde** = OK, Éxito
- **Amarillo** = Info, Advertencias
- **Cyan** = Etapas del proceso
- **Magenta** = Pasos numerados
- **Barras visuales** = Confianza: `[##########......] 50%`

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo LICENSE para más detalles.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Si tienes problemas o preguntas, por favor abre un issue en GitHub.

---

**Nota**: Este sistema está optimizado para música SHRANZ/Hard Techno, pero funciona con cualquier género electrónico.
