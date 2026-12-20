# How to update hemstratgroup.org

Same system as maripuerta.com: edit a file on GitHub, click **Commit changes**, and the site publishes itself in 2–4 minutes (watch the **Actions** tab: ✅ done, ❌ error).

| To change… | Open |
|---|---|
| Home page | `content/en/index.md` and `content/es/index.md` |
| About, Expertise, Services, Track Record, Workshops, Contact | `content/en/<page>.md` and `content/es/<page>.md` |
| Team members and bios (both languages) | `team.yml` |
| Insights (articles) | `content/en/insights/` and `content/es/insights/` |
| Email, phone, social links, menu | `site.yml` |
| Images | `assets/img/` |

Every page exists twice: once in English (`content/en/`) and once in Spanish (`content/es/`), with the same file name. Remember to update both.

## Add a publication or experience item (`track-record.md`)

```
      - title: "Title of the article"
        link: https://link-to-the-article
        authors: Name One & Name Two
        venue: Journal name
        year: 2027
```

## Add a media quote (`track-record.md`, under "In the media")

```
      - outlet: Name of the outlet
        title: Headline of the article
        link: https://link-to-the-article
        person: Maria Puerta Riera
```

## Add an insight (article)

In `content/en/insights/` click **Add file → Create new file**, name it like `2027-01-15-short-title.md`:

```
---
title: Title of the article
date: 2027-01-15
author: Maria I. Puerta Riera
topic: Politics
summary: One or two sentences for the card.
---
Text of the article. Leave a blank line between paragraphs.
```

Use the **same file name** in `content/es/insights/` for the Spanish version.

## Add a photo to a team member

Upload it to `assets/img/`, then in `team.yml` add under the person's name:

```
    photo: /assets/img/file-name.jpg
```

The same rules as always: a space after every colon, and the same indentation as the blocks around it.
