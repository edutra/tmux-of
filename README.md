# tmux-of

Abra arquivos com o aplicativo padrão do desktop sem sair do tmux.
Pressione **Ctrl+b → o → f** e digite o caminho no popup.

## Instalação

Use Linux com sessão gráfica, tmux 3.3 ou superior, Bash, Python 3.9+
com curses e xdg-open (xdg-utils). Testado no tmux 3.8.

Adicione a linha antes da inicialização do [TPM](https://github.com/tmux-plugins/tpm).
Se usar [tmux-od](https://github.com/edutra/tmux-od), coloque tmux-of depois dele.

```tmux
set -g @plugin 'edutra/tmux-of'
```

Recarregue a configuração e pressione **prefixo → I** (maiúsculo).
Para instalar manualmente, clone o repositório e adicione ao tmux.conf
a linha abaixo, ajustando o caminho.

```tmux
run-shell '~/Projects/tmux-of/of.tmux'
```

## Uso

O popup herda o estilo do tmux e parte da pasta atual do painel.
Em `~/Projects`, digite `test.html` para abrir `~/Projects/test.html`.
A partir de qualquer pasta, use `~/Projects/test.html`. Também são aceitos
caminhos absolutos, `./` e `../`. Digite espaços literalmente, sem aspas.
As sugestões mostram as entradas da pasta digitada que começam com o
texto informado. Digite um ponto para revelar arquivos ocultos.

| Tecla | Ação |
| --- | --- |
| Tab | Completar o trecho comum ou a opção selecionada. Sem trecho comum, usar a primeira opção |
| Ctrl+n ou ↓ | Próxima sugestão |
| Ctrl+p ou ↑ | Sugestão anterior |
| Ctrl+h | Subir um nível a partir da pasta das sugestões |
| Ctrl+l | Entrar na pasta ou abrir o arquivo selecionado. Sem seleção, usar o caminho exato ou a primeira sugestão |
| Enter | Entrar na pasta ou abrir o arquivo pelo xdg-open |
| ← / →, Home / End | Mover o cursor |
| Ctrl+u | Limpar o campo |
| Esc | Cancelar |

O plugin usa a tabela de teclas `tmux-od`. O atalho original do tmux para
o próximo painel passa a ser **prefixo → o → o**. Com tmux-od instalado,
**prefixo → o → d** continua abrindo o explorador de arquivos.

O aplicativo é iniciado na máquina do servidor tmux. Em SSH, é preciso
acesso à sessão gráfica dessa máquina. Erros imediatos de abertura aparecem
no popup. Falhas posteriores do aplicativo podem ocorrer depois que ele fechar.

## Testes

Execute `python3 tests/test_popup.py`. Os testes usam servidores tmux
isolados e um substituto temporário de xdg-open.

## Licença

[MIT](LICENSE)
