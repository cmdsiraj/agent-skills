# Draft format

    { "target": "ExampleCo Charge Nurse", "paper": "letter", "max_pages": 1,
      "summary": { "text": "...", "facts": ["id"] },
      "sections": [
        { "heading": "Experience",
          "items": [ { "item": "clinic-nurse",
                       "bullets": [ { "text": "...", "facts": ["clinic-nurse-01"] } ] } ] },
        { "heading": "Skills", "lines": [ { "text": "...", "facts": ["id"] } ] } ] }

- A section has `items` or `lines`, not both. `max_pages`: 0 means no limit (academic CVs); default 2.
- `summary` is optional. `paper` is letter or a4.
- Name, contact, title, employer and dates come from the knowledge base.
- A bullet may cite only facts of its own item.
- Headings: Experience, Education, Skills, Projects, Certifications, Licensure, Awards,
  Volunteer Experience, Publications, Clinical Experience, Teaching Experience,
  Research Experience, Additional Experience, Activities.
