# Student Management System – DevOps Pipeline

**DevOps (SEN-429) – Assignment 2, Fall 2026**
Fiza Khan (02-131232-048), BSE-7C, Bahria University Karachi Campus

A Flask + PostgreSQL web app (add, view, update and delete students) with an end-to-end DevOps workflow:
Git/GitHub, GitHub Actions CI, pytest, Docker, Docker Compose, Terraform and Ansible.

## Project structure
```
app/                       Flask application and HTML templates
tests/test_app.py          Automated test cases (pytest)
Dockerfile                 Application image
docker-compose.yml         App + PostgreSQL services
.github/workflows/ci.yml   GitHub Actions CI pipeline
terraform/                 main.tf, variables.tf, outputs.tf (local Docker provider)
ansible/                   inventory.ini, playbook.yml
```

## Branches
- `main`: stable code
- `development`: integration branch
- `feature/*`: feature branches, merged into `development`

## Run tests
```bash
pip install -r requirements.txt
pytest -v
```

## CI pipeline
Runs on every push and pull request to `main` and `development`:
checkout → set up Python → install dependencies → flake8 → pytest → Docker image build.

## Run with Docker
```bash
docker build -t sms-app:1.0 .
docker run -d --name sms-single -p 5000:5000 sms-app:1.0
```

## Deploy with Docker Compose
```bash
docker compose up -d --build
```
Open http://localhost:5000

To deploy a new version:
```powershell
$env:APP_VERSION="2.0"; docker compose up -d --build
```

## Terraform (local Docker, no cloud)
Provisions a Docker network, a volume, the PostgreSQL image, and the database and app containers.
```bash
cd terraform
terraform init
terraform validate
terraform plan
terraform apply
terraform output
terraform destroy
```
The app runs at http://localhost:8080. On Windows, the provider host in `main.tf` is `npipe:////.//pipe//docker_engine`.

## Ansible (run in WSL/Ubuntu)
Creates the app directory, copies the source, installs dependencies into a virtualenv, writes the `.env` file and creates the logs directory.
```bash
cd ansible
ansible-playbook -i inventory.ini playbook.yml
```
Running it a second time reports `changed=0`, which shows the playbook is idempotent.