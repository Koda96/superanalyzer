#!/usr/bin/env python3
"""
Batch processing script for analyzing multiple FLAC files
"""

import sys
from pathlib import Path
from flac_analyzer import HardTechnoAnalyzer
import json
from datetime import datetime


def batch_process(directory, recursive=False):
    """
    Process all FLAC files in a directory
    """
    path = Path(directory)
    
    if not path.exists():
        print(f"❌ Directorio no encontrado: {path}")
        return
    
    # Find all FLAC files
    if recursive:
        flac_files = list(path.rglob('*.flac')) + list(path.rglob('*.FLAC'))
    else:
        flac_files = list(path.glob('*.flac')) + list(path.glob('*.FLAC'))
    
    if not flac_files:
        print(f"❌ No se encontraron archivos FLAC en {path}")
        return
    
    print("="*70)
    print(f"🎛️  PROCESAMIENTO POR LOTES - Hard Techno Analyzer")
    print("="*70)
    print(f"📁 Directorio: {path}")
    print(f"📊 Archivos encontrados: {len(flac_files)}")
    print(f"🔄 Modo recursivo: {'Sí' if recursive else 'No'}")
    print("="*70)
    print()
    
    results = []
    successful = 0
    failed = 0
    
    start_time = datetime.now()
    
    for i, flac_file in enumerate(flac_files, 1):
        try:
            print(f"\n{'='*70}")
            print(f"📀 Procesando {i}/{len(flac_files)}: {flac_file.name}")
            print(f"{'='*70}")
            
            analyzer = HardTechnoAnalyzer(str(flac_file))
            output_file = analyzer.analyze()
            
            results.append({
                'file': str(flac_file),
                'status': 'success',
                'output': str(output_file)
            })
            successful += 1
            
        except Exception as e:
            print(f"\n❌ Error procesando {flac_file.name}: {str(e)}")
            results.append({
                'file': str(flac_file),
                'status': 'error',
                'error': str(e)
            })
            failed += 1
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    # Print summary
    print("\n" + "="*70)
    print("📊 RESUMEN DEL PROCESAMIENTO POR LOTES")
    print("="*70)
    print(f"✅ Exitosos: {successful}/{len(flac_files)}")
    print(f"❌ Fallidos: {failed}/{len(flac_files)}")
    print(f"⏱️  Tiempo total: {duration:.1f}s ({duration/60:.1f} min)")
    print(f"⚡ Promedio por archivo: {duration/len(flac_files):.1f}s")
    print("="*70)
    
    # Save batch report
    report_path = path / f'batch_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    report = {
        'directory': str(path),
        'total_files': len(flac_files),
        'successful': successful,
        'failed': failed,
        'duration_seconds': duration,
        'timestamp': datetime.now().isoformat(),
        'results': results
    }
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n📄 Reporte guardado: {report_path}")


def main():
    if len(sys.argv) < 2:
        print("🎛️  Procesamiento por Lotes - Hard Techno Analyzer")
        print("="*70)
        print("\nUso:")
        print("  python batch_process.py <directorio> [--recursive]")
        print("\nOpciones:")
        print("  --recursive, -r    Buscar archivos FLAC en subdirectorios")
        print("\nEjemplo:")
        print("  python batch_process.py /ruta/a/musica")
        print("  python batch_process.py /ruta/a/musica --recursive")
        sys.exit(1)
    
    directory = sys.argv[1]
    recursive = '--recursive' in sys.argv or '-r' in sys.argv
    
    batch_process(directory, recursive)


if __name__ == '__main__':
    main()


