<p align="center">
  <a href="https://jihooni97.github.io/RunCat-Neo-Runners/"><img src=".github/banner.png" alt="Tiny Loops" width="100%"></a>
</p>
<p align="center">
  <strong>Little animations. Big personality.</strong><br>
  Tiny Loops is an unofficial collection of pixel art runners for <a href="https://github.com/runcat-dev/RunCatNeo">RunCat Neo</a> on macOS.
</p>
<p align="center">
  <a href="https://jihooni97.github.io/RunCat-Neo-Runners/"><b>Open gallery ↗</b></a> &nbsp;·&nbsp; <b>English</b> · <a href="README.ko.md">한국어</a> &nbsp;·&nbsp; <a href="#installation">Installation</a> &nbsp;·&nbsp; <a href="https://github.com/Jihooni97/RunCat-Neo-Runners/releases/tag/v1.0.0">All downloads</a>
</p>

## Two close encounters

<table>
<tr>
<td align="center" width="50%">
  <img width="360" src="runcat-catnap/catnap-preview.png" alt="Catnap"><br>
  <strong>Catnap</strong><br>
  <sub>An orange tabby takes an unexpected trip.</sub><br><br>
  <a href="https://github.com/Jihooni97/RunCat-Neo-Runners/releases/download/v1.0.0/catnap.zip"><strong>↓ Download ZIP</strong></a>
</td>
<td align="center" width="50%">
  <img width="360" src="runcat-heavyhog/heavyhog-preview.png" alt="Heavy Hog"><br>
  <strong>Heavy Hog</strong><br>
  <sub>The pig stays put. The saucer comes down.</sub><br><br>
  <a href="https://github.com/Jihooni97/RunCat-Neo-Runners/releases/download/v1.0.0/heavyhog.zip"><strong>↓ Download ZIP</strong></a>
</td>
</tr>
</table>

Both runners have transparent backgrounds. See them on light and dark menu bars below.

<details>
<summary>Compare at 72 × 36 pixels</summary>

![Catnap](runcat-catnap/catnap-menu.png)
![Heavy Hog](runcat-heavyhog/heavyhog-menu.png)

</details>

## Winter nights

<table>
<tr>
<td align="center" width="33%">
  <img width="360" src="runcat-winterlight/winterlight-preview.png" alt="Aurora Cabin"><br>
  <strong>Aurora Cabin</strong><br>
  <sub>A warm window under the northern lights.</sub><br><br>
  <a href="https://github.com/Jihooni97/RunCat-Neo-Runners/releases/download/v1.0.0/winterlight.zip"><strong>↓ Download ZIP</strong></a>
</td>
<td align="center" width="33%">
  <img width="360" src="runcat-snowglow/snowglow-preview.png" alt="Snow and Starlight"><br>
  <strong>Snow and Starlight</strong><br>
  <sub>Golden trails over blue snowdrifts.</sub><br><br>
  <a href="https://github.com/Jihooni97/RunCat-Neo-Runners/releases/download/v1.0.0/snowglow.zip"><strong>↓ Download ZIP</strong></a>
</td>
<td align="center" width="33%">
  <img width="360" src="runcat-snowfall/snowfall-preview.png" alt="Snow and Meteors"><br>
  <strong>Snow and Meteors</strong><br>
  <sub>Chunky snowflakes against a black sky.</sub><br><br>
  <a href="https://github.com/Jihooni97/RunCat-Neo-Runners/releases/download/v1.0.0/snowfall.zip"><strong>↓ Download ZIP</strong></a>
</td>
</tr>
</table>

## Installation

1. Open [RunCat Neo](https://apps.apple.com/app/id6757801838) and choose **Download ZIP** under a runner above. Keep the ZIP intact.
2. From the menu bar, open **RunCat Neo → Settings → Runner → Custom Runners**.
3. Click the **⌄** next to **Add Custom Runner** and choose **Import from ZIP**.
4. Open the downloaded ZIP, check the preview in the editor and save it. Select the new runner from the list.

> **Got a folder instead?** Turn off automatic extraction in your browser and download the ZIP again. GitHub’s **Code → Download ZIP** includes the whole repository and cannot be imported as a runner.

<details>
<summary>Build the runners from source</summary>

Each ZIP contains bilingual names in `metadata.json` and 30 PNG frames at 72 × 36 pixels. To change the colors or timing, edit a generator and run it from the repository root. Python 3.9+ is all you need. Each command regenerates its frames, ZIPs and previews.

```sh
python3 runcat-catnap/make_catnap.py
python3 runcat-heavyhog/make_heavyhog.py
python3 make_winter.py  # winterlight + snowglow
python3 runcat-snowfall/make_snowfall.py
```

</details>

---

[Suggest a runner or report a bug](https://github.com/Jihooni97/RunCat-Neo-Runners/issues) · Tiny Loops is independent and has no affiliation with the RunCat Neo team.
