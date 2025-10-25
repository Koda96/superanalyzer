#!/usr/bin/env python3
"""
Análisis completo con exportación automática a Rekordbox
Este script es todo-en-uno: analiza y exporta directamente a formato Rekordbox
"""

import sys
from pathlib import Path
from flac_analyzer import HardTechnoAnalyzer
from rekordbox_exporter import export_single_track, export_multiple_tracks

try:
    from logger import logger
    USE_COLORS = True
except ImportError:
    USE_COLORS = False
    class DummyLogger:
        def __getattr__(self, name):
            return lambda *args, **kwargs: print(*args) if args else None
    logger = DummyLogger()


def analyze_and_export_single(flac_file):
    """
    Analiza un track con precision ultra-fina y exporta a Rekordbox
    """
    logger.header("SUPERANALYZER - SHRANZ/HARD TECHNO ULTRA-FINE")
    
    logger.feature_list("ANALISIS DE PRECISION ULTRA-FINA", [
        "Separacion de frecuencias: sub-bass, kick, bass, mids, highs, air",
        "Deteccion de kicks distorsionados (tipico SHRANZ)",
        "Analisis armonico: tonnetz, chroma, spectral contrast",
        "Groove pockets y patrones hipnoticos",
        "Vocales: aislados, con kick, atmosfericos",
        "Drops clasificados: Hard, Main, Energy, Groove",
        "Scoring de confianza: 55%-98% en cada hot cue"
    ])
    
    # Analizar (ya exporta a Rekordbox automaticamente)
    logger.step(1, 2, "Analizando audio con precision ultra-fina")
    logger.divider()
    
    analyzer = HardTechnoAnalyzer(flac_file)
    analysis_json = analyzer.analyze()
    
    logger.divider()
    logger.success("Analisis y exportacion completados")
    logger.step(2, 2, "Proceso finalizado")
    
    # Mostrar resumen visual
    import json
    with open(analysis_json, 'r') as f:
        data = json.load(f)
    
    logger.analysis_summary(data)
    
    # Instrucciones finales
    output_dir = analyzer.output_dir
    logger.box([
        "ARCHIVOS GUARDADOS EN: analyzed_tracks/",
        "",
        "1. Revisa .rekordbox_tiempos.txt",
        "   (Scores de confianza visuales)",
        "",
        "2. Importa en Rekordbox:",
        "   File -> Import -> rekordbox xml",
        f"   Archivo: {Path(analysis_json).stem}.rekordbox.xml",
        "",
        "3. Hot cues >85% = listos",
        "   Hot cues <85% = revisar rapido"
    ])
    
    return analysis_json


def analyze_and_export_folder(folder_path, recursive=False):
    """
    Analiza todos los FLACs de una carpeta y exporta a Rekordbox
    """
    print("="*70)
    print("ANALISIS MASIVO Y EXPORTACION A REKORDBOX")
    print("="*70)
    print()
    
    path = Path(folder_path)
    
    # Find FLAC files
    if recursive:
        flac_files = list(path.rglob('*.flac')) + list(path.rglob('*.FLAC'))
    else:
        flac_files = list(path.glob('*.flac')) + list(path.glob('*.FLAC'))
    
    if not flac_files:
        print(f"No se encontraron archivos FLAC en {path}")
        return None
    
    print(f"Encontrados {len(flac_files)} archivos FLAC")
    print()
    
    analysis_files = []
    
    # Analyze each track
    for i, flac_file in enumerate(flac_files, 1):
        print(f"\n{'='*70}")
        print(f"Procesando {i}/{len(flac_files)}: {flac_file.name}")
        print(f"{'='*70}")
        
        try:
            analyzer = HardTechnoAnalyzer(str(flac_file))
            analysis_json = analyzer.analyze()
            analysis_files.append(analysis_json)
        except Exception as e:
            print(f"Error analizando {flac_file.name}: {e}")
    
    # Export all to single Rekordbox XML
    if analysis_files:
        print("\n" + "="*70)
        print("EXPORTANDO TODOS LOS TRACKS A REKORDBOX")
        print("="*70)
        print()
        
        rekordbox_xml = export_multiple_tracks(
            analysis_files,
            str(path / 'rekordbox_collection.xml')
        )
        
        return rekordbox_xml
    
    return None


def main():
    if len(sys.argv) < 2:
        print("="*70)
        print("ANALYZER + REKORDBOX EXPORTER")
        print("="*70)
        print()
        print("Este script analiza tracks y exporta directamente a Rekordbox XML")
        print()
        print("Uso:")
        print("  python analyze_for_rekordbox.py <archivo.flac>")
        print("  python analyze_for_rekordbox.py <directorio>")
        print("  python analyze_for_rekordbox.py <directorio> --recursive")
        print()
        print("Ejemplos:")
        print("  python analyze_for_rekordbox.py track.flac")
        print("  python analyze_for_rekordbox.py C:\\Music\\HardTechno")
        print("  python analyze_for_rekordbox.py C:\\Music --recursive")
        print()
        print("Genera:")
        print("  • archivo.analysis.json - Datos del análisis")
        print("  • archivo.rekordbox.xml - Para importar en Rekordbox")
        print()
        print("Para importar en Rekordbox:")
        print("  1. File -> Import -> rekordbox xml")
        print("  2. Selecciona el archivo .rekordbox.xml")
        print("  3. Las hot cues apareceran automaticamente")
        print()
        sys.exit(1)
    
    path = Path(sys.argv[1])
    recursive = '--recursive' in sys.argv or '-r' in sys.argv
    
    if path.is_file() and path.suffix.lower() == '.flac':
        # Single file
        analyze_and_export_single(str(path))
    
    elif path.is_dir():
        # Directory
        analyze_and_export_folder(str(path), recursive)
    
    else:
        print(f"Archivo o directorio no valido: {path}")
        sys.exit(1)
    
    print("\n" + "="*70)
    print("PROCESO COMPLETADO")
    print("="*70)
    print()
    print("Proximos pasos:")
    print("   1. Abre Rekordbox")
    print("   2. File -> Import -> rekordbox xml")
    print("   3. Selecciona el archivo .rekordbox.xml generado")
    print("   4. Tus hot cues estaran listos")
    print()


if __name__ == '__main__':
    main()

