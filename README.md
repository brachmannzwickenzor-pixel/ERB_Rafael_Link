# ERB Rafael Link (versão base, sem IA)

`Alexa → servidor HTTPS (/alexa) → fila → app Windows (consulta a cada 2,5 s)`

Requisitos: Node.js 18+, Python 3.10+ (com Tcl/Tk, padrão no instalador) e Windows 10/11.

## 1. Servidor local
```bat
cd server
npm install
copy .env.example .env
npm start
```
Preencha o `PIN` no `.env` antes de iniciar.

## 2. Publicar no Render (grátis)
1. Suba a pasta para o GitHub.
2. No Render: **New > Web Service**, escolha o repositório.
3. Root Directory: `server`. Build: `npm install`. Start: `npm start`.
4. Em **Environment**: `PIN`, `ALEXA_SKILL_ID`, `VERIFICAR_ASSINATURA=true`.

O plano grátis hiberna sem uso; com o app aberto, as consultas o mantêm acordado. Com o PC desligado, a primeira chamada da Alexa pode falhar. A fila fica em memória e zera se o servidor reiniciar. Comandos expiram em 60 s.

## 3. Skill na Alexa
1. Em developer.amazon.com/alexa/console/ask, crie uma skill **Custom**, idioma **Português (BR)**, "Provision your own".
2. **Interaction Model > JSON Editor**: cole `alexa/interaction-model-pt-BR.json`, salve e faça o **Build**.
3. **Endpoint > HTTPS**: `https://<seu-dominio>/alexa`. Certificado: *subdomain of a domain that has a wildcard certificate* (caso do `onrender.com`).
4. Copie o Skill ID para `ALEXA_SKILL_ID`. Teste na aba **Test** (Development), com a mesma conta Amazon do seu Echo.

Exemplo: "Alexa, abrir rafael link" e depois "bloquear tela com o pin ..." (seu PIN).

## 4. App Windows
```bat
cd app
py -m pip install -r requirements.txt
py app.py
```
Informe a URL (sem `/alexa`) e o PIN. Para gerar o `.exe`, rode `build.bat`; o resultado fica em `app\dist\`.
Para iniciar com o Windows, coloque um atalho do `.exe` em `shell:startup`.

## 5. GitHub
```bat
git init
git add .
git commit -m "ERB Rafael Link 1.0"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/ERB-Rafael-Link.git
git push -u origin main
```

## Segurança
- O PIN é falado em voz alta e fica em texto puro no `config.json`. Não reutilize senha de banco ou cartão.
- Após 5 erros há bloqueio de 5 minutos.
- "desligar" e "reiniciar" esperam 15 s; cancele com `shutdown /a`.
- "pausar musica" e "mutar" alternam (repetir desfaz).
