# COSMIC Noir — sistema visual

Redesenho "all black" dos ícones de apps COSMIC e das pastas (places) do
Pop!_OS 24.04. Nada foi recolorido nem filtrado: cada ícone foi redesenhado em
SVG sobre a grade abaixo. As geometrias estão em `src/build_icons.py`. O script
só guarda as partes compartilhadas (materiais, borda de luz, encaixe no pixel)
e as coordenadas desenhadas de cada glifo.

## 1. Grade

| Item | Valor (unidades na grade de 128) |
|---|---|
| Prancheta | 128 × 128 (`viewBox="0 0 128 128"` em todos os tamanhos) |
| Área útil | 112 × 112, de 8 a 120 (margem de 8) |
| Keyline quadrado | 104 × 104 (12–116) — Settings, Startup |
| Keyline paisagem | 112 × 88–92 — Monitor, Term, Player, Workspaces, Screenshot, pasta |
| Keyline retrato | 84 × 112 — Calculator; 92 × 104 — Edit |
| Sombra | só na margem inferior (até y ≈ 124) |

**Raios** seguem a regra concêntrica *raio interno = raio externo − recuo*:

| Peça | Raio |
|---|---|
| Ladrilho quadrado | 24 |
| Corpo paisagem/retrato | 16 |
| Tela ou poço recuado 8 | 8 |
| Cartões e teclas | 8 |
| Pasta | 8 |

## 2. Material — preto fosco em 4 planos

Cada plano é um gradiente vertical sutil, mais claro em cima e mais escuro embaixo.

| Plano | Uso | Topo → base |
|---|---|---|
| P−1 `recess` | telas, vidro, poços | `#030304 → #0E0F11` |
| P−½ `back` | placas de trás (fundo da pasta) | `#17181B → #09090B` |
| P0 `body` | corpo principal | `#2A2B2F → #111214` |
| P+1 `raised` | peças sobre o corpo (teclas, cartões, lente) | `#3B3D42 → #1B1C20` |

## 3. Borda de luz

- Traço interno de 2,5 u, recortado pela própria forma (`clipPath`). É ele que
  descola o ícone de wallpapers escuros.
- Em P0 e P+1, um gradiente branco: 50–58 % no topo, 15–20 % a 30 % da altura,
  ~10 % na base. As laterais continuam visíveis em fundo escuro.
- Em P−1 a borda se inverte: sombra preta no topo e um fio de luz de 16 % na
  base, o que dá profundidade de poço.
- A sombra de contato é feita só com cópias deslocadas (y+2 a 24 % e y+4 a
  10 %). **Nenhum filtro de blur** em nenhum arquivo.

## 4. Glifo

- Uma cor só: branco-gelo `#EEF0F3`.
- Traço uniforme de **8 u**, com pontas e junções arredondadas:
  - 1 px em 16 px (8 u);
  - 2 px em 24 px (10,67 u: o único tamanho em que 8 u viraria 1,5 px borrado);
  - 2 px em 32 px;
  - 3 px em 48 px, 4 px em 64 px, 8 px em 128 px.
- Formas sólidas (cabeça de nota, triângulo de play, foguete, câmera) são
  preenchidas na mesma cor.
- Texturas secundárias (a grade do Monitor) usam fio de 1,5 u a 10 % de
  opacidade e só aparecem de 48 px para cima.

## 5. Cor de destaque (uma só)

`#EB4677` é o accent do sistema (`#B6174B`) clareado para ter contraste sobre o
preto. Aparece em **um detalhe por ícone**, no máximo ~5 % da área. As pastas de
places ficam 100 % preto e branco, porque aparecem em massa no gerenciador de
arquivos.

| Ícone | Detalhe em destaque |
|---|---|
| Launcher | cabo da lupa |
| Workspaces | barra de título da janela ativa |
| AppLibrary | ponto no ladrilho central |
| Startup Configuration | chama do foguete |
| Settings | botão do toggle |
| Monitor | ponto "ao vivo" no fim do traçado |
| Store | fita do pacote |
| Files | aba da pasta |
| Calculator | tecla "=" |
| Edit | ponta da caneta |
| Term | cursor `_` |
| Player | parte já tocada da barra de progresso |
| Screenshot | centro da lente |
| Viewer | planeta |
| InitialSetup | brilho |

## 6. Metáforas mantidas

Silhueta e metáfora seguem os originais:

- Launcher: 3 ladrilhos + lupa.
- Workspaces: área com 3 janelas.
- AppLibrary: grade 3×3.
- Startup: ladrilho com foguete.
- Settings: disco com toggle.
- Monitor: tela com pulso.
- Store: caixa aberta com pacotes e seta.
- Files: pasta.
- Calculator: aparelho com teclado e barra "=".
- Edit: folha com linhas e caneta.
- Term: `>_`.
- Player: tela com play e progresso.
- Screenshot: moldura tracejada com câmera.
- Viewer: quadro com paisagem.
- InitialSetup: engrenagens com brilho.
- Places: pasta de duas placas com o emblema do original; lixeira em forma de
  balde; bookmarks em forma de etiqueta.

## 7. Tamanhos ópticos

| Tamanho | Desenho |
|---|---|
| 48, 64, 128, 256, scalable | desenho mestre de 128 |
| 32 | mestre com geometria em múltiplos de 4 u (= pixel inteiro); alguns ícones simplificados (Settings sem disco, teclado 3×3 na Calculator) |
| 24 | traço de 2 px, bordas encaixadas no pixel, menos detalhes |
| 16 | desenho próprio: menos elementos (2 janelas viram blocos, uma engrenagem só, teclado 3×3) e emblemas de pasta desenhados direto na grade de pixels, com traços de 1 px centrados em meio pixel |

## 8. Arquivos

```
index.theme              Inherits=Cosmic,Pop,hicolor
{16,24,32,48,64,128,256}x*/{apps,places}/*.svg
scalable/{apps,places}/*.svg   (MinSize=40: abaixo disso valem os desenhos pequenos)
src/build_icons.py       gerador (python3 src/build_icons.py reescreve os SVGs)
src/board.py, zoom.py    pranchas de verificação (GdkPixbuf/librsvg + pycairo do sistema)
```

Apps cobertos:

- com.system76.Cosmic{Launcher, Workspaces, AppLibrary, Settings, Monitor,
  Store, Files, Edit, Term, Player, Screenshot, Viewer, InitialSetup}
- os botões da doca: CosmicPanel{Launcher, Workspaces, App}Button
- best.ellie.StartupConfiguration
- dev.edfloreshz.Calculator

Places cobertos:

- folder e folder-{documents, download, music, pictures, videos, templates,
  publicshare, remote, recent}
- user-{home, desktop, trash, bookmarks}
- extras, para não ficarem com o visual antigo: user-trash-full, folder-open,
  folder-drag-accept

## 9. Aplicar e reverter

Aplicar:

```sh
for f in ~/.config/cosmic/com.system76.CosmicTheme.{Light,Dark}/v2/icon_theme \
         ~/.config/cosmic/com.system76.CosmicTk/v1/icon_theme; do
  mkdir -p "$(dirname "$f")"; printf '"CosmicNoir"' > "$f"; done
gsettings set org.gnome.desktop.interface icon-theme 'CosmicNoir'
pkill -x cosmic-panel
```

Reverter:

```sh
rm -f ~/.config/cosmic/com.system76.CosmicTheme.{Light,Dark}/v2/icon_theme
printf '"Cosmic"' > ~/.config/cosmic/com.system76.CosmicTk/v1/icon_theme
gsettings set org.gnome.desktop.interface icon-theme 'Cosmic'
pkill -x cosmic-panel
# opcional: rm -rf ~/.local/share/icons/CosmicNoir
```
