# Detritus releases

Downloads, the website and the update feed for Detritus, a Mac app that finds and cleans leftovers from developer tools.

- Website: https://detritusapp.com
- Download: [latest release](https://github.com/ciaochiang/detritus-releases/releases/latest). The app updates itself after that.
- Problems or ideas: [open an issue](https://github.com/ciaochiang/detritus-releases/issues/new).

## Changing the website

`index.html` is the home page in English. `zh-tw/`, `ja/` and `sitemap.xml` are written from it:

1. Change `index.html`.
2. Put the new texts into `translations/zh-tw.json` and `translations/ja.json`. The app's own words are used
   everywhere, and only the interface is translated: names of what Detritus finds stay English.
3. Run `python3 translate.py`. It says which texts have no translation, and stops there.

The guides (`guides/`, `zh-tw/guides/`, `ja/guides/`) are written by hand, each language on its own. Change what a guide
says in all three.

Each language has its own pictures in `assets/shots/<folder>/`.
