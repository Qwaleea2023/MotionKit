[English](./README.md) · [Русский](./README.ru.md) · [Español](./README.es.md) · [简体中文](./README.zh-CN.md) · **Português (Brasil)** · [Deutsch](./README.de.md)

![MotionKit — Captura de movimento a partir de vídeo](./motionkit-cover.jpg)

# MotionKit 0.1.0

Transforme um vídeo curto de uma pessoa em animação 3D no seu PC. Escolha o trecho e o modo de correção de contatos. Você recebe arquivos FBX e BVH, as coordenadas das articulações e um vídeo sincronizado para conferir o movimento.

**Windows x64 · GPU NVIDIA · RGB MoCap + GEM-X · 30 quadros por segundo**

O MotionKit organiza as etapas de processamento, aplica os ajustes escolhidos, inicia a exportação e confere a duração. Também exibe duas vistas do esqueleto ao lado do vídeo original. O [RGB MoCap, de toyxyz](https://github.com/toyxyz/toyxyz_RGBMocap), e o GEM-X estimam as poses, corrigem os contatos e exportam a animação do esqueleto.

O processamento é local. Você instala o RGB MoCap e baixa os arquivos dos modelos separadamente. O repositório não inclui gravações, pesos dos modelos nem animações prontas.

## Início rápido

Se você já configurou o RGB MoCap e o GEM-X, vá para a etapa 3. A interface está em russo. As instruções mostram os nomes que aparecem na tela com a tradução em português. Você também pode [usar o PowerShell](#executar-pelo-powershell).

1. Instale a versão do RGB MoCap para Windows em uma pasta com caminho curto e permissão de gravação. Execute `install.cmd`. Feche o RGB MoCap antes de executar `Setup_GEMX.cmd`. Consulte os termos de uso de cada componente de terceiros.
2. Abra `RGBMoCap.cmd` e selecione **GEM-X → Model Manager → Download All**. Quando os downloads terminarem, use **Help → Check System** para verificar o ambiente. A instalação e o download dos modelos exigem acesso à internet. Veja o [guia do GEM-X](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/models/GEMX.md).
3. Coloque a pasta `MotionKit` no mesmo diretório que a pasta `RGBMoCap` ou `toyxyz_RGBMocap`. Execute `Start.cmd`. Se o programa solicitar um caminho, selecione o arquivo `RGBMoCap.cmd` da sua instalação. Você também pode definir a variável `RGBMOCAP_HOME` com o caminho da pasta que contém esse arquivo. O MotionKit usa o Python que vem com o RGB MoCap.
4. Clique em **Проверить установку** (Verificar instalação). Selecione o arquivo em **Видео** (Vídeo) e a pasta de destino em **Куда сохранить** (Salvar em). Preencha **Начало, с** (Início) e **Конец, с** (Fim) em segundos. Deixe o fim em branco para processar até o último quadro. Para o primeiro teste, use um trecho de 2 a 5 segundos sem cortes, com a câmera fixa e os pés e as mãos visíveis.
5. Escolha o modo em **Движение** (Movimento) e o esqueleto em **Экспорт** (Exportação). Marque **Добавить меш манекена в FBX** para incluir a malha do manequim. Clique em **Обработать видео** (Processar vídeo) e depois em **Открыть результат** (Abrir resultados). Confira `export/review.mp4` antes de importar o FBX no seu editor.

## Modos de correção de contatos

| Modo | Interface | Valor de `--preset` | Suavização | Contatos |
| --- | --- | --- | --- | --- |
| Caminhada | Ходьба | `ground` | Normal | Os dois pés no mesmo plano |
| Parkour | Паркур | `parkour` | Leve | Pés e palmas das mãos em alturas diferentes |
| Rolamentos | Перекаты | `floorwork` | Leve | Pés, palmas das mãos e corpo no mesmo plano |
| Sem correção | Без коррекции | `raw` | Desativada | Movimento original do GEM-X |

Cada execução processa um trecho contínuo de 4 a 1.800 quadros, com duração máxima de 60 segundos. Para gravações mais longas, defina o intervalo. Se houver cortes, processe cada tomada separadamente.

Se notar deslizamentos, giros rápidos ou partes do corpo encobertas, compare o resultado corrigido com a captura original. As posições de contato são estimativas. Cabe ao animador ajustar os apoios à geometria dos obstáculos, reconstruir as poses ocultas e refinar as acrobacias mais complexas.

## Arquivos gerados

Cada execução cria uma pasta `take_…` e preserva as tomadas anteriores.

| Arquivo | Conteúdo |
| --- | --- |
| `export/soma.fbx`, `export/soma.bvh` | Animação do esqueleto SOMA. O BVH é compatível com o perfil Generic / Blender. O FBX pode incluir ossos auxiliares. |
| `export/manny.fbx` ou `export/quinn.fbx` | Animação do manequim escolhido do UE5, com malha opcional. Para usar o esqueleto UEFN, faça o retargeting em uma etapa separada. |
| `export/review.mp4` | Vídeo sem áudio com as vistas XY e ZY da pose SOMA antes da transferência para o manequim. Nas duas vistas, a pelve fica centralizada no eixo horizontal. O turquesa indica o lado esquerdo da pessoa filmada e o laranja, o direito. |
| `export/joints.csv` | Índice do quadro a partir de zero, tempo em segundos e coordenadas globais de 77 articulações SOMA em centímetros, com o eixo Y para cima. As posições são registradas antes do deslocamento para a origem na exportação. |
| `export/solver.json` | Relatório do cálculo de contatos, gerado quando a correção está ativa. |
| `report.json` | Configurações, número de quadros, tamanhos dos arquivos e somas de verificação SHA-256. |
| `capture/`, `process.log` | Projeto local do RGB MoCap e registro de diagnóstico. Guarde esses arquivos para futuras edições. |

**Mantenha as pastas das tomadas fora do repositório.** Elas contêm quadros do vídeo original e caminhos locais.

Para ajustar os contatos, abra `capture/project.json` no RGB MoCap. Confira os intervalos de apoio das mãos e dos pés, aplique a correção e exporte novamente pelo RGB MoCap. Para editar no Cascadeur, exporte o manequim com a malha e crie o rig de controle separadamente.

## Executar pelo PowerShell

Execute estes comandos na pasta MotionKit. O exemplo considera que a pasta `RGBMoCap` está ao lado dela. Os comandos verificam a instalação e processam o trecho de 1 a 4 segundos de `clip.mp4` com o modo de parkour e o esqueleto do Manny.

```powershell
$env:RGBMOCAP_HOME = (Resolve-Path '..\RGBMoCap').Path
$python = Join-Path $env:RGBMOCAP_HOME 'runtime\python.exe'
& $python -I -B -X utf8 .\motionkit.py --check
& $python -I -B -X utf8 .\motionkit.py .\clip.mp4 --start 1 --end 4 --preset parkour --target manny --out .\output
```

| Opção | Valores ou função |
| --- | --- |
| `--preset` | `ground`, `parkour`, `floorwork` ou `raw` |
| `--target` | `soma`, `manny` ou `quinn` |
| `--mesh` | Inclui a malha do manequim |
| `--rgb` | Especifica o caminho de instalação do RGB MoCap |

O código de saída 0 indica que a execução foi concluída com sucesso. Se houver erro, consulte `process.log` na pasta da tomada. Se o programa não abrir, confira se a instalação do RGB MoCap para Windows contém `runtime/python.exe` e `cli_boot.py`.

## Armazenamento e compatibilidade

Em um PC de teste com Windows e uma RTX 3080, o RGB MoCap e o modelo GEM-X ocuparam cerca de 23,6 GB. A medição contou apenas uma vez os arquivos com links físicos e excluiu o cache de downloads e os vídeos. Reserve de 45 a 50 GB livres para uma instalação nova. O consumo real varia conforme as versões e o sistema de arquivos.

Um teste com três segundos de vídeo e correção de contatos gerou cerca de 45 MB de dados de trabalho, incluindo as exportações. Reserve espaço adicional para vídeos mais longos.

Os testes incluíram duas execuções locais de 90 e 30 quadros e a reimportação de FBX no Blender 4.5. A versão do RGB MoCap para Windows usada nos testes tem o manifesto datado de 2026-11-25. Mudanças na interface de linha de comando ou no formato do cache SOMA podem exigir ajustes no MotionKit.

O MotionKit funciona sem Unreal Editor, Houdini, Kimodo, MotionBricks ou Cascadeur.
