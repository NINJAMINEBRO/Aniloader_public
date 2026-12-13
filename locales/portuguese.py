"""Portuguese (Brazil) interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "Configurações",
    "Update": "Atualizar",
    "Update to {build}": "Atualizar para {build}",
    "Installed build: {build}": "Versão instalada: {build}",
    "Available build: {build}": "Versão disponível: {build}",
    "Type something...": "Digite algo...",
    "Confirm": "Confirmar",
    "Back": "Voltar",
    "Under Development": "Em desenvolvimento",
    "Invalid URL": "URL inválida",
    "No enabled providers or languages for this site": "Nenhum provedor ou idioma ativado para este site",
    "No enabled providers for this site": "Nenhum provedor ativado para este site",
    "No enabled languages for this site": "Nenhum idioma ativado para este site",
    "fetching titles: {sites}": "buscando títulos: {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "Atualizar o Aniloader",
    "Update from build {installed} to {available}?": "Atualizar da versão {installed} para a {available}?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "A nova versão é baixada e iniciada, e esta é removida assim que for fechada.",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "{downloading} download(s) em andamento e {queued} na fila serão cancelados.  Episódios baixados pela metade são excluídos e podem voltar para a fila depois de reiniciar.",
    "Yes": "Sim",
    "No": "Não",
    "Downloading…": "Baixando…",
    "Update failed": "Falha na atualização",
    "Could not install the update:": "Não foi possível instalar a atualização:",
    "No release has been published yet.": "Nenhuma versão foi publicada ainda.",
    "The version file lists a newer build, but there is no release to download from.":
        "O arquivo de versão indica uma versão mais nova, mas não há nenhuma publicação para baixar.",
    "The newest release has no .exe attached, so there is nothing to install.":
        "A publicação mais recente não tem um .exe anexado, então não há nada para instalar.",
    "The download ended early - check your connection and try again.":
        "O download terminou antes do fim - verifique sua conexão e tente de novo.",
    "The download failed - check your connection and try again.":
        "O download falhou - verifique sua conexão e tente de novo.",
    "Could not save the download:": "Não foi possível salvar o download:",
    "Could not download the update:": "Não foi possível baixar a atualização:",
    "Could not clear the previous build at:": "Não foi possível remover a versão anterior em:",
    "Delete that file and try again.": "Exclua esse arquivo e tente de novo.",
    "Could not move the current build aside:": "Não foi possível mover a versão atual:",
    "Updating needs write access to the app's folder.":
        "A atualização precisa de permissão de escrita na pasta do app.",
    "Could not install the new build:": "Não foi possível instalar a nova versão:",
    "The update installed but would not start:": "A atualização foi instalada, mas não inicia:",
    "Start it yourself from:": "Inicie-a manualmente a partir de:",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "A atualização foi instalada, mas fechou logo depois de iniciar (código de saída {code}).",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(nova tentativa {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "ffmpeg não encontrado - instale-o, adicione-o ao seu PATH e tente de novo",
    "already downloaded - skipping": "já baixado - pulando",
    "could not create folder {folder}: {error}": "não foi possível criar a pasta {folder}: {error}",
    "skipped: {language} / {provider} not available": "pulado: {language} / {provider} indisponível",
    "Trying {combination}": "Tentando {combination}",
    "error with {provider}: {error}": "erro com {provider}: {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "Todos os downloads foram concluídos.",
    "The PC will shut down in {seconds} seconds.": "O PC será desligado em {seconds} segundos.",
    "The PC will shut down in 1 second.": "O PC será desligado em 1 segundo.",
    "Cancel shutdown": "Cancelar desligamento",
    "Closing this window lets the shutdown go ahead.":
        "Se você fechar esta janela, o PC será desligado mesmo assim.",
    "Could not cancel the shutdown - run {command} to stop it.":
        "Não foi possível cancelar o desligamento - execute {command} para interrompê-lo.",

    # --- Series pages -------------------------------------------------------
    "From:": "De:",
    "To:": "Até:",
    "Fetching seasons…": "Buscando temporadas…",
    "No episodes found": "Nenhum episódio encontrado",
    "Error: {message}": "Erro: {message}",
    "Ep. {number} - {title}": "Ep. {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "Ep. {number} - {title}  (Geral: {overall})",
    "Movie {number} - {title}": "Filme {number} - {title}",
    "Episode {number}": "Episódio {number}",
    "{count} episode": "{count} episódio",
    "{count} episodes": "{count} episódios",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "até {quality} (o hanime.tv não oferece 1080p sem conta)",
    "This doesn't look like a hanime.tv video link.": "Isto não parece um link de vídeo do hanime.tv.",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "O aniworld.to recusou a solicitação (HTTP 403) e o navegador de reserva também não conseguiu passar",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "O s.to recusou a solicitação (HTTP 403) e o navegador de reserva também não conseguiu passar",
    "Language: {names}": "Idioma: {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "Nenhum idioma do animepahe ativado - mostrando legendado. Escolha um em Configurações → Idiomas",
    "Only available as {languages} - switch it on in Settings → Languages":
        "Disponível apenas como {languages} - ative em Configurações → Idiomas",
    "no {language}": "sem {language}",
    "not on animepahe": "não está no animepahe",
    "animepahe does not have season {seasons}": "o animepahe não tem a temporada {seasons}",
    "animepahe does not have seasons {seasons}": "o animepahe não tem as temporadas {seasons}",
    "starts at episode {number}": "começa no episódio {number}",
    "missing episode {numbers}": "falta o episódio {numbers}",
    "missing episodes {numbers}": "faltam os episódios {numbers}",
    "+{count} more": "+{count} a mais",
    "Japanese · Sub": "Japonês · Legendado",

    # --- Settings -----------------------------------------------------------
    "General": "Geral",
    "Search bars": "Barras de pesquisa",
    "Providers": "Provedores",
    "Languages": "Idiomas",
    "Support": "Suporte",
    "App language:": "Idioma do app:",
    "Restart Aniloader to switch to this language.": "Reinicie o Aniloader para mudar para este idioma.",
    "Theme:": "Tema:",
    "Dark": "Escuro",
    "Light": "Claro",
    "Neon": "Neon",
    "Neon color:": "Cor neon:",
    "Aqua": "Água",
    "Green": "Verde",
    "Pink": "Rosa",
    "Purple": "Roxo",
    "Orange": "Laranja",
    "Yellow": "Amarelo",
    "Blue": "Azul",
    "Red": "Vermelho",
    "White": "Branco",
    "Max quality:": "Qualidade máx.:",
    "Min quality:": "Qualidade mín.:",
    "Shutdown when done": "Desligar ao terminar",
    "ON": "SIM",
    "OFF": "NÃO",
    "Simultaneous DLs:": "Downloads simultâneos:",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "Mais de 4 ao mesmo tempo pode reduzir a qualidade de vez em quando em alguns servidores - recomenda-se 3-4.",
    "Download delay:": "Intervalo entre downloads:",
    "Retries:": "Novas tentativas:",
    "Set Download Path": "Definir pasta de downloads",
    "No path set": "Nenhuma pasta definida",
    "Select Download Folder": "Selecionar pasta de downloads",
    "Open Download Folder": "Abrir pasta de downloads",
    "Could not open the download folder:": "Não foi possível abrir a pasta de downloads:",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "Verifique se ela ainda existe e se a unidade está conectada, ou defina outra pasta de downloads.",
    "Website": "Site",
    "Search bar": "Barra de pesquisa",
    "Caching": "Cache",
    "Cache duration:": "Duração do cache:",
    "days": "dias",
    "Drag to reorder  ·  click to toggle": "Arraste para reordenar  ·  clique para alternar",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "Precisa de ajuda, encontrou um bug ou tem uma ideia?  Fale comigo no Discord, ou encontre abaixo o código-fonte e a versão mais recente.",
    "Questions, bug reports and announcements": "Dúvidas, relatos de bugs e avisos",
    "Source code and releases": "Código-fonte e versões",
    "Official download page": "Página oficial de download",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "Criar relatório de bug (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "O download não funciona?  Pressione F12 em qualquer lugar do Aniloader, ou clique abaixo, para salvar um relatório de bug na pasta do programa - depois envie esse arquivo junto com a sua mensagem.",
    "Bug report saved": "Relatório de bug salvo",
    "Send this file along with a short description of what went wrong.":
        "Envie este arquivo junto com uma breve descrição do que deu errado.",
    "Open folder": "Abrir pasta",
    "Bug report": "Relatório de bug",
    "Could not save the bug report:": "Não foi possível salvar o relatório de bug:",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "Pesquise uma série ou cole um link",
    "Downloading": "Baixando",
    "Pending": "Pendentes",
    "Failed": "Com falha",
    "Nothing downloading": "Nada sendo baixado",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "Pesquise uma série acima, escolha os episódios e confirme - os downloads aparecem aqui.",
    "The queue is empty": "A fila está vazia",
    "Episodes wait here until a download slot is free.":
        "Os episódios esperam aqui até abrir uma vaga de download.",
    "Starting…": "Iniciando…",
    "Cancelling…": "Cancelando…",
    "Retry {count}/{limit}": "Nova tentativa {count}/{limit}",
    "Cancel download": "Cancelar download",
    "Remove from queue": "Remover da fila",
    "Clear queue": "Limpar fila",
    "Remove every waiting episode from the queue": "Remover da fila todos os episódios em espera",
    "Queued {count} episodes": "{count} episódios na fila",
    "Queued 1 episode": "1 episódio na fila",
    "Nothing new to download": "Nada novo para baixar",
    "{count} already downloaded": "{count} já baixados",
    "{count} already queued": "{count} já na fila",
    "Removed from the queue": "Removido da fila",
    "Queue cleared": "Fila limpa",
    "{count} episodes removed": "{count} episódios removidos",
    "1 episode removed": "1 episódio removido",
    "Undo": "Desfazer",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "Nenhum download com falha",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "Os downloads que esgotam as novas tentativas aparecem aqui, com o que deu errado e uma forma de tentar de novo.",
    "Select a failed download to see what went wrong.":
        "Selecione um download com falha para ver o que deu errado.",
    "Retry": "Tentar de novo",
    "Retry all": "Tentar todos de novo",
    "Queue every failed download again, first":
        "Colocar todos os downloads com falha na fila de novo, na frente",
    "Retry selected": "Tentar selecionados de novo",
    "Retry {count}": "Tentar {count} de novo",
    "Dismiss": "Descartar",
    "Dismiss selected": "Descartar selecionados",
    "Dismiss {count}": "Descartar {count}",
    "Clear list": "Limpar lista",
    "Remove every entry from the Failed list": "Remover todas as entradas da lista de falhas",
    "Copy link": "Copiar link",
    "Copy links": "Copiar links",
    "Copy error": "Copiar erro",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "Copia o erro e o registro da tentativa, em inglês - para um relatório de bug ou uma mensagem pedindo ajuda",
    "Technical details": "Detalhes técnicos",
    "Failed at": "Falhou em",
    "Attempts": "Tentativas",
    "{run} of {allowed}": "{run} de {allowed}",
    "Saving to": "Salvando em",
    "Episode page": "Página do episódio",
    "The host said: {detail}": "O servidor respondeu: {detail}",
    "{count} downloads selected": "{count} downloads selecionados",
    "Yesterday, {time}": "Ontem, {time}",
    "Link copied": "Link copiado",
    "{count} links copied": "{count} links copiados",
    "Error details copied": "Detalhes do erro copiados",
    "Retrying {count} downloads first": "Tentando {count} downloads de novo primeiro",
    "Retrying the download first": "Tentando o download de novo primeiro",
    "Nothing to retry": "Nada para tentar de novo",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "Ative um provedor e um idioma para {sites} nas Configurações para tentar o resto de novo.",
    "{count} can no longer be downloaded with this version.":
        "{count} não podem mais ser baixados com esta versão.",
    "Dismissed": "Descartado",
    "{count} dismissed": "{count} descartados",
    "Failed list cleared": "Lista de falhas limpa",
    "{count} entries removed": "{count} entradas removidas",
    "1 entry removed": "1 entrada removida",
    "Download failed": "Falha no download",
    "{count} downloads failed": "{count} downloads falharam",
    "Latest: {episode} - {reason}": "O mais recente: {episode} - {reason}",
    "View": "Ver",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "Cancelado",
    "You cancelled this download. Retry to start it again.":
        "Você cancelou este download. Tente de novo para recomeçá-lo.",
    "ffmpeg not found": "ffmpeg não encontrado",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "Coloque o ffmpeg.exe ao lado do Aniloader, ou instale o ffmpeg e adicione-o ao seu PATH.",
    "Nothing enabled to try": "Nada ativado para tentar",
    "Enable at least one of this website's providers and languages in Settings.":
        "Ative nas Configurações pelo menos um provedor e um idioma deste site.",
    "Could not save the file": "Não foi possível salvar o arquivo",
    "Check that the download folder exists, can be written to and has free space.":
        "Verifique se a pasta de downloads existe, permite gravação e tem espaço livre.",
    "Unexpected error": "Erro inesperado",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "Algo deu errado no Aniloader. Pressione F12 para salvar um relatório de bug e envie-o.",
    "Access denied by the host (403)": "Acesso negado pelo servidor (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "O link do stream expirou ou o servidor o recusou. Tentar de novo mais tarde costuma funcionar.",
    "Video not found on the host (404)": "Vídeo não encontrado no servidor (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "O servidor não tem mais este vídeo. Ativar mais provedores nas Configurações pode ajudar.",
    "Too many requests (429)": "Solicitações demais (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "O servidor está limitando os downloads. Aumente o intervalo entre downloads em Configurações → Geral e tente de novo.",
    "Network error": "Erro de rede",
    "The connection failed or timed out. Check your internet connection and retry.":
        "A conexão falhou ou expirou. Verifique sua conexão com a internet e tente de novo.",
    "No link for your languages and providers": "Nenhum link para seus idiomas e provedores",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "Este episódio não está disponível nos idiomas e provedores que você ativou. Ative mais nas Configurações.",
    "No working stream found": "Nenhum stream funcionando encontrado",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "Todos os links foram testados, mas nenhum pôde ser baixado na sua faixa de qualidade. Tente de novo mais tarde, amplie a faixa ou ative mais provedores.",
    "See the technical details, or press F12 to save a bug report.":
        "Veja os detalhes técnicos ou pressione F12 para salvar um relatório de bug.",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "{count} baixando",
    "{count} pending": "{count} pendentes",
    "{count} failed": "{count} com falha",
    "Show the failed downloads": "Mostrar os downloads com falha",
    "Try again": "Tentar de novo",
    "Close": "Fechar",
    "Copy path": "Copiar caminho",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "Japonês · Legendas em inglês",
    "English Dub": "Dublagem em inglês",
    "Japanese · German Sub": "Japonês · Legendas em alemão",
    "German Dub": "Dublagem em alemão",
    "Japanese · Portuguese (Brazil) Sub": "Japonês · Legendas em português (Brasil)",
    "Japanese · Spanish Sub": "Japonês · Legendas em espanhol",
    "Japanese · Spanish (Latin America) Sub": "Japonês · Legendas em espanhol (América Latina)",
    "Japanese · French Sub": "Japonês · Legendas em francês",
    "Japanese · Indonesian Sub": "Japonês · Legendas em indonésio",
    "Japanese · Thai Sub": "Japonês · Legendas em tailandês",
    "Japanese · Vietnamese Sub": "Japonês · Legendas em vietnamita",
}
