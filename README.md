# Student Management System – DevOps Pipeline (SEN-429 Assignment 2)

Flask + PostgreSQL CRUD app with Git, GitHub Actions, pytest, Docker, Docker Compose, Terraform (Docker provider) and Ansible.

## Project structure
```
app/                  Flask app (add / view / update / delete students)
tests/test_app.py     6 pytest test cases
Dockerfile            App image
docker-compose.yml    App + PostgreSQL
.github/workflows/ci.yml   GitHub Actions CI
terraform/            main.tf, variables.tf, outputs.tf (local Docker provider)
ansible/              inventory.ini, playbook.yml
```

## Prerequisites
Git, Python 3.10+, Docker Desktop (or Docker Engine), Terraform, Ansible.
Windows users: run Ansible inside WSL (Ubuntu), because Ansible doesn't run natively on Windows.

---

## Task 1 – Source Code Management (Git + GitHub)
Create an **empty** repo on GitHub (e.g. `student-management-devops`), then:
```bash
git init
git branch -M main

# Commit 1
git add app run.py requirements.txt .gitignore
git commit -m "Add Flask Student Management System with CRUD"

# Commit 2
git add tests
git commit -m "Add automated pytest test cases"

# Commit 3
git add Dockerfile .dockerignore docker-compose.yml .github
git commit -m "Add Docker, Compose and GitHub Actions CI"

git remote add origin https://github.com/<your-username>/student-management-devops.git
git push -u origin main

# development branch
git checkout -b development
git push -u origin development

# feature branch -> merge into development
git checkout -b feature/iac-config
git add terraform ansible README.md
git commit -m "Add Terraform and Ansible configuration"
git push -u origin feature/iac-config

git checkout development
git merge --no-ff feature/iac-config -m "Merge feature/iac-config into development"
git push
```
Screenshots: `git log --oneline --graph --all`, the GitHub branches page, the commits page.

## Task 2 & 3 – CI with GitHub Actions + Automated Testing
Locally first:
```bash
pip install -r requirements.txt
pytest -v
```
Pushing to `main` or `development` starts `.github/workflows/ci.yml` automatically. The workflow:
checkout → setup Python → install deps (build) → flake8 (code quality) → pytest → docker build.
Screenshots: the GitHub **Actions** tab with a green run, plus the expanded "Run automated tests" step and the local `pytest -v` output.

## Task 4 – Docker
```bash
docker build -t sms-app:1.0 .
docker images
docker run -d --name sms-single -p 5000:5000 sms-app:1.0     # uses SQLite inside the container
docker ps                                                   # open http://localhost:5000
docker stop sms-single && docker rm sms-single

docker compose up -d --build        # app + PostgreSQL
docker compose ps
```
Screenshots: build output, `docker images`, `docker ps` (showing port mapping `0.0.0.0:5000->5000`), the browser.

## Task 5 – Terraform (local Docker provider, no cloud)
Build the image first (`docker build -t sms-app:1.0 .`). Windows: change the provider `host` in `main.tf` as noted in the comment.
```bash
cd terraform
terraform init
terraform validate
terraform plan
terraform apply          # type yes   -> app at http://localhost:8080
terraform output
terraform destroy        # type yes
```
Resources: docker_network, docker_volume, docker_image, 2× docker_container. Variables are in `variables.tf`, outputs in `outputs.tf`.
To pass a variable on the command line: `terraform apply -var="app_external_port=9090"`.
Screenshot each of the 6 commands.

## Task 6 – Ansible
```bash
cd ansible
ansible-playbook -i inventory.ini playbook.yml     # run 1: tasks show "changed"
ansible-playbook -i inventory.ini playbook.yml     # run 2: changed=0  -> idempotency
```
Configuration tasks: create the app directory, copy the source, install Python dependencies into a virtualenv, write the `.env` environment file, create the logs directory.
Screenshot both PLAY RECAPs side by side: the second shows `changed=0`, which proves idempotency.

## Task 7 – Deployment + Update
```bash
docker compose up -d --build
```
Open http://localhost:5000 and show each function: **Add** a student, **View** the list, **Edit** (update) one, **Delete** one. Take one screenshot per function.

**Updating the app:** make a visible change (e.g. change the `<h1>` text in `app/templates/index.html`) and deploy version 2.0:
```bash
git checkout -b feature/ui-update
# edit index.html
git commit -am "Update UI heading"
git checkout development && git merge feature/ui-update && git push

APP_VERSION=2.0 docker compose up -d --build        # Windows PowerShell: $env:APP_VERSION="2.0"; docker compose up -d --build
docker compose ps
```
The page heading now shows **v2.0**, and the data is still there because it lives in the Postgres volume. Screenshot before (v1.0) and after (v2.0).

Cleanup: `docker compose down` (add `-v` to also delete the database volume).
