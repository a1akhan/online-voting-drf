# Как загрузить проект на GitHub

## 1. Инициализация

```bash
git init
git add .
git commit -m "Initial commit: Online Voting project"
```

## 2. Создай новый пустой репозиторий на GitHub

Например: `online-voting-drf`

## 3. Подключи удалённый репозиторий

```bash
git remote add origin <YOUR_GITHUB_REPO_URL>
git branch -M main
git push -u origin main
```

## Пример

```bash
git remote add origin https://github.com/yourname/online-voting-drf.git
git branch -M main
git push -u origin main
```
