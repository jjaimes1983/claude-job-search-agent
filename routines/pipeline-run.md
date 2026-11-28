# Scheduled-task prompt (v2)

The `job-search-setup` skill creates the scheduled task with this text. To do it by hand, create a scheduled task in Claude (Cowork) that needs your computer, connect your job-search folder, and paste the block below with `{{FOLDER}}` replaced by the folder's name.

---

Run the job-search pipeline now. Load the `job-pipeline-run` skill and follow it exactly. The job-search folder is "{{FOLDER}}" (in the device shell: `$HOME/mnt/{{FOLDER}}`); its `config.yaml` holds every setting for this run. Nobody is watching: don't ask questions, make reasonable choices and state them in the summary. Never apply to a job, submit a form, or send, reply to or delete any email. Never open or log in to LinkedIn. Never print or read back anything in `secrets/`.
