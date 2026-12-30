"""Build a portable project archive without local credentials or records."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def main():
    files = [ROOT / name for name in (
        'app.py', 'README.md', 'BEGINNER_GUIDE.md', 'requirements.txt', 'packages.txt', 'pytest.ini',
        '.env.example', '.gitignore', '.streamlit/config.toml', 'data/.gitkeep',
    )]
    for folder in ('modules', 'pages', 'utils', 'tests', 'scripts'):
        files.extend((ROOT / folder).glob('*.py'))
    samples = ROOT / 'data' / 'sample_documents'
    for name in ('invoice.jpg', 'invoice.jpeg', 'invoice.png', 'text.pdf', 'scanned.pdf', 'poor.png'):
        if (samples / name).is_file():
            files.append(samples / name)
    destination = ROOT / 'Invoice-Studio.zip'
    with ZipFile(destination, 'w', compression=ZIP_DEFLATED) as archive:
        for file in files:
            archive.write(file, Path('Invoice-Studio') / file.relative_to(ROOT))
    print(f'Created {destination} with {len(files)} files')


if __name__ == '__main__':
    main()
