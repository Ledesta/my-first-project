# Amharic Intelligence Academy

A static website for learning Amharic: an eight-week beginner course, the Feedel in seven weeks, a level check, spaced review cards, and pages for families and teachers. No build step, no server code and no outside services. Upload the folder to any web host and open `index.html`.

| File | What it holds |
| --- | --- |
| `js/data.js` | All teaching content. Edit this to correct or add Amharic. |
| `js/app.js` | Lessons, quizzes, tracing, review and progress |
| `css/site.css` | Design |
| `studio.html` | Recording page for the teacher (not linked from the site) |
| `audio/` | Recordings, plus `index.json` listing them. Play buttons appear only for listed lines. |
| `wordpress/` | WordPress plugin. `wordpress/build.sh` makes the zip to upload under Plugins > Add New. It serves the course at `/academy/` and the recording page at `/academy/studio/`. |
| `check-content.js` | `node check-content.js` confirms that Feedel words use only letters already taught |

Recordings are matched by position (`u1-d0` is week 1, first dialogue line), so re-record a line if you reorder the lists in `data.js`.

Learner progress is kept in the learner's own browser.

**Before public launch:** all Amharic and all pronunciation lines need review by a native-speaking teacher.

Fonts: Newsreader, Figtree, Noto Serif Ethiopic and Noto Sans Ethiopic, under the SIL Open Font License 1.1.
