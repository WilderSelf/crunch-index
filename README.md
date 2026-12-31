# Crunch Index

How crunchy is each tabletop RPG, and where does the crunch come from? Each game gets an overall score from 1 to 10 plus six area scores: Build, Resolve, Tactics, Tracking, Systems and Reference. The scores measure mechanical load, not quality.

The site is plain static files in `docs/`. All game data is in `docs/games.json`.

`python3 publish.py <source folder>` checks the data and copies a new version of the site into `docs/`. Commit and push to publish it.
