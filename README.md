# 10Boot Guides

The source of [guides.10boot.com](https://guides.10boot.com/): short, structured Old School RuneScape guides.

Each guide is one text file in `guides/`. To add one, copy `guides/_template.md`, fill it in and commit to `main`. GitHub builds and publishes the site by itself. The steps and writing rules are in [CLAUDE.md](CLAUDE.md).

To preview: `pip install -r requirements.txt`, `python3 src/build.py`, then `python3 -m http.server -d site` and open http://localhost:8000.

## Credits

- Item and prayer icons: Jagex, from the OSRS Wiki through [osrs-icons](https://github.com/Dava96/osrs-icons), CC BY-NC-SA 3.0
- Fonts: built from [RuneStar fonts](https://github.com/RuneStar/fonts), CC0
- Colours: [SkelsPanels OSRS Style Guide](https://skelspanels.com/osrs/styleguide/)

This is a fan-made site. Jagex does not run or endorse it.
