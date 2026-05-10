# Como subir um projeto para o GitHub do zero

Este guia explica o processo desde o inicio, pensando em quem esta comecando agora com Git e GitHub.

O exemplo usa este projeto:

- Pasta local: `C:\Users\João Victor\OneDrive\Desktop\Ciencia_Dados\Pipeline\tutotirial_pipeline_weather_vjoao`
- Repositorio GitHub: `https://github.com/Jvfgcunha/Pipeline_etl_wehather_Data`
- Branch principal: `main`

## 1. Entendendo o basico

Antes dos comandos, vale separar tres ideias:

- Git: ferramenta que controla as versoes do projeto no seu computador.
- GitHub: site onde voce guarda uma copia online do repositorio.
- Repositorio: a pasta do projeto controlada pelo Git.

Quando voce "sobe para o GitHub", normalmente faz este fluxo:

1. Entra na pasta do projeto.
2. Confere quais arquivos mudaram.
3. Adiciona os arquivos ao Git.
4. Cria um commit.
5. Envia o commit para o GitHub com `git push`.

## 2. Abrindo o terminal na pasta certa

No PowerShell, entre na pasta do projeto:

```powershell
cd "C:\Users\João Victor\OneDrive\Desktop\Ciencia_Dados\Pipeline\tutotirial_pipeline_weather_vjoao"
```

As aspas sao importantes porque o caminho pode ter espacos ou caracteres especiais.

## 3. Verificando se a pasta ja usa Git

Rode:

```powershell
git status
```

Se aparecer algo como `On branch main`, a pasta ja e um repositorio Git.

Se aparecer erro dizendo que nao e um repositorio Git, inicialize com:

```powershell
git init
git branch -M main
```

Neste projeto, a pasta ja estava com Git configurado.

## 4. Verificando arquivos que nao devem ir para o GitHub

Antes de subir o projeto, confira o `.gitignore`.

Neste projeto, o `.gitignore` impede que arquivos sensiveis ou pesados sejam enviados, por exemplo:

```gitignore
.venv/
logs/
.env
data/*.json
data/*.parquet
```

Isso e importante porque:

- `.env` pode ter senhas, tokens ou chaves de API.
- `.venv/` pode ser muito pesado e e recriado localmente.
- `logs/` geralmente contem arquivos temporarios.
- arquivos em `data/` podem ser grandes ou gerados pelo pipeline.

Para conferir se o `.env` esta sendo rastreado pelo Git:

```powershell
git ls-files .env
```

Se nao aparecer nada, ele nao esta versionado. Isso e o ideal.

## 5. Conferindo o estado do projeto

Use:

```powershell
git status --short --branch
```

Exemplo de saida limpa:

```text
## main
```

Isso significa que nao havia arquivos novos ou modificados pendentes de commit.

Quando existem arquivos modificados, a saida pode mostrar algo como:

```text
 M README.md
?? docs/COMO_SUBIR_NO_GITHUB_D0.md
```

Significado:

- `M`: arquivo modificado.
- `??`: arquivo novo, ainda nao rastreado pelo Git.

## 6. Criando um commit

Quando houver arquivos novos ou modificados, adicione ao Git:

```powershell
git add README.md docs/COMO_SUBIR_NO_GITHUB_D0.md
```

Ou, para adicionar tudo que mudou:

```powershell
git add .
```

Depois crie o commit:

```powershell
git commit -m "Adiciona documentacao de publicacao no GitHub"
```

Um commit e como uma foto oficial do estado do projeto naquele momento.

## 7. Verificando o repositorio remoto

O remoto e o endereco do repositorio no GitHub.

Para ver os remotos configurados:

```powershell
git remote -v
```

Neste projeto, o remoto correto e:

```text
https://github.com/Jvfgcunha/Pipeline_etl_wehather_Data.git
```

Se o remoto estiver errado, ajuste com:

```powershell
git remote set-url origin https://github.com/Jvfgcunha/Pipeline_etl_wehather_Data.git
```

Se ainda nao existir remoto, adicione com:

```powershell
git remote add origin https://github.com/Jvfgcunha/Pipeline_etl_wehather_Data.git
```

## 8. Enviando para o GitHub

Para enviar a branch `main` para o GitHub:

```powershell
git push -u origin main
```

O `-u` conecta a branch local `main` com a branch remota `origin/main`.

Depois disso, nos proximos envios, basta usar:

```powershell
git push
```

## 9. O que aconteceu neste projeto

Neste projeto, primeiro havia um remoto configurado com o nome errado:

```text
https://github.com/Jvfgcunha/Pipeline_etl_weather_Data.git
```

Ao tentar buscar o repositorio, o GitHub respondeu:

```text
Repository not found
```

O repositorio correto informado foi:

```text
https://github.com/Jvfgcunha/Pipeline_etl_wehather_Data
```

Entao o remoto foi corrigido com:

```powershell
git remote set-url origin https://github.com/Jvfgcunha/Pipeline_etl_wehather_Data.git
```

Depois o projeto foi enviado com:

```powershell
git push -u origin main
```

Resultado:

```text
branch 'main' set up to track 'origin/main'.
main -> main
```

Isso significa que o projeto foi publicado com sucesso no GitHub.

## 10. Fluxo do dia a dia

Depois da primeira publicacao, o fluxo normal e:

```powershell
git status
git add .
git commit -m "Descreva aqui o que mudou"
git push
```

Exemplo:

```powershell
git status
git add .
git commit -m "Atualiza documentacao do projeto"
git push
```

## 11. Erros comuns

### Repository not found

Possiveis causas:

- O nome do repositorio esta errado.
- O repositorio ainda nao foi criado no GitHub.
- O repositorio e privado e sua maquina nao esta autenticada.
- A URL do remoto esta incorreta.

Como conferir:

```powershell
git remote -v
```

Como corrigir:

```powershell
git remote set-url origin URL_CORRETA_DO_REPOSITORIO
```

### Nothing to commit

Se aparecer:

```text
nothing to commit, working tree clean
```

Significa que nao existem mudancas novas para salvar em commit.

### Arquivo sensivel apareceu no Git

Se um arquivo como `.env` aparecer no `git status`, nao suba antes de corrigir.

Confira se `.env` esta no `.gitignore`.

Se ele ja tiver sido adicionado ao Git por engano:

```powershell
git rm --cached .env
git commit -m "Remove arquivo de ambiente do controle de versao"
```

O `--cached` remove o arquivo do Git, mas mantem o arquivo no seu computador.

## 12. Checklist antes de subir

Antes de rodar `git push`, confira:

- O projeto esta na pasta correta.
- O `.env` nao esta sendo versionado.
- O `.gitignore` tem as pastas e arquivos temporarios.
- O `git status` mostra apenas mudancas que voce quer subir.
- O remoto aponta para o repositorio certo.
- A mensagem do commit explica bem o que mudou.

## 13. Comandos principais

Resumo dos comandos mais usados:

```powershell
git status
git add .
git commit -m "Mensagem do commit"
git remote -v
git remote set-url origin URL_DO_REPOSITORIO
git push -u origin main
git push
```
