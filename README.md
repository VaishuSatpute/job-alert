# Job alert

1. Create a new empty repo on GitHub named `job-alert`.
2. In Git Bash, inside this folder:

       git init -b main
       git add .
       git commit -m "Add job alert"
       git remote add origin https://github.com/VaishuSatpute/job-alert.git
       git push -u origin main

3. On GitHub: set Watch to "All Activity" so new issues are emailed to you.
4. Open Actions > Daily job alert > Run workflow to test it.

Add or remove companies in `companies.json`. The `slug` is the last part of the
company's job board address, such as job-boards.greenhouse.io/SLUG,
jobs.lever.co/SLUG or jobs.ashbyhq.com/SLUG.
