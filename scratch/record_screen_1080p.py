import os
import time
import ctypes
import winsound
import win32api
import win32con
from PIL import ImageGrab, Image, ImageDraw

# Configurações de DPI para garantir coordenadas 1:1 no Windows
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2) # PROCESS_PER_MONITOR_DPI_AWARE
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# Configurações da Gravação
FPS = 12                  # Frames por segundo
FRAME_DELAY = 1.0 / FPS
MAX_DURATION = 60         # Duração máxima em segundos
# Recorte personalizado para capturar apenas o viewport da página web
TOP_CROP = 125            # Remove abas, barra de URL e favoritos do navegador (topo)
BOTTOM_CROP = 95          # Remove a barra de tarefas do Windows e rodapé do navegador (rodapé)

OUTPUT_WIDTH = 1920       # Mantém a largura cheia da tela
OUTPUT_HEIGHT = 1080 - TOP_CROP - BOTTOM_CROP  # Mantém a altura nativa recortada (860px) para evitar distorção/estiramento

def beep_start():
    winsound.Beep(1000, 100)
    time.sleep(0.05)
    winsound.Beep(1200, 150)

def beep_stop():
    winsound.Beep(800, 150)
    time.sleep(0.05)
    winsound.Beep(600, 200)

def main():
    output_dir = r"c:\Users\Inteli\Documents\G05\g05\assets"
    if not os.path.exists(output_dir):
        output_dir = r"c:\Users\Inteli\Documents\G05\g05"
        
    output_path = os.path.join(output_dir, "fluxo6_gravado.gif")
    
    print("=" * 60)
    print(" GRAVADOR DE TELA 1920x1080 (APENAS VIEWPORT DO NAVEGADOR)")
    print("=" * 60)
    print(f"Configuração de Recorte: Topo={TOP_CROP}px | Rodapé={BOTTOM_CROP}px")
    print(f"Salvando em: {output_path}")
    print("Preparando gravação... Mude para a janela que deseja gravar.")
    
    # Contagem regressiva com beeps
    for i in range(3, 0, -1):
        print(f"Começando em {i}...")
        winsound.Beep(600, 100)
        time.sleep(0.9)
        
    print("\n>>> GRAVANDO! Realize o fluxo da aplicação. <<<")
    print("Pressione 'ESC' ou 'Q' para parar e salvar a gravação.")
    beep_start()
    
    frames = []
    max_frames = FPS * MAX_DURATION
    
    try:
        for frame_idx in range(max_frames):
            frame_start = time.time()
            
            # Verificar se o usuário quer parar a gravação
            if (win32api.GetAsyncKeyState(win32con.VK_ESCAPE) & 0x8000) or \
               (win32api.GetAsyncKeyState(ord('Q')) & 0x8000):
                print("\nInterrupção manual detectada pelo usuário.")
                break
                
            # Obter posição atual do mouse
            mouse_x, mouse_y = win32api.GetCursorPos()
            
            # Capturar a tela inteira
            screen_img = ImageGrab.grab()
            screen_w, screen_h = screen_img.size
            
            # Aplicar o recorte da área de interesse (viewport do navegador)
            crop_box = (0, TOP_CROP, screen_w, screen_h - BOTTOM_CROP)
            cropped_img = screen_img.crop(crop_box)
            crop_w, crop_h = cropped_img.size
            
            # Redimensionar para 1920x1080
            resized_img = cropped_img.resize((OUTPUT_WIDTH, OUTPUT_HEIGHT), Image.Resampling.LANCZOS)
            
            # Converter para RGBA para desenhar o cursor transparente
            rgba_img = resized_img.convert('RGBA')
            overlay = Image.new('RGBA', rgba_img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            # Limitar a posição do cursor na área recortada
            cursor_rel_x = mouse_x
            cursor_rel_y = mouse_y - TOP_CROP
            
            if cursor_rel_x < 0: cursor_rel_x = 0
            if cursor_rel_x > crop_w: cursor_rel_x = crop_w
            if cursor_rel_y < 0: cursor_rel_y = 0
            if cursor_rel_y > crop_h: cursor_rel_y = crop_h
            
            # Mapear as coordenadas para a imagem de saída (1920x1080)
            cursor_final_x = int(cursor_rel_x * (OUTPUT_WIDTH / crop_w))
            cursor_final_y = int(cursor_rel_y * (OUTPUT_HEIGHT / crop_h))
            
            # Desenhar o destaque amarelo do cursor (highlighter)
            r_outer = 24
            draw.ellipse(
                [cursor_final_x - r_outer, cursor_final_y - r_outer, cursor_final_x + r_outer, cursor_final_y + r_outer],
                fill=(255, 255, 0, 70),      # Amarelo translúcido
                outline=(255, 140, 0, 130),  # Borda laranja translúcida
                width=2
            )
            
            # Desenhar o cursor simulado (círculo branco pequeno com borda preta)
            r_inner = 4
            draw.ellipse(
                [cursor_final_x - r_inner, cursor_final_y - r_inner, cursor_final_x + r_inner, cursor_final_y + r_inner],
                fill=(255, 255, 255, 255),
                outline=(0, 0, 0, 255),
                width=1
            )
            
            # Combinar imagem e overlay
            final_frame = Image.alpha_composite(rgba_img, overlay).convert('RGB')
            frames.append(final_frame)
            
            # Manter taxa de FPS aproximada
            elapsed = time.time() - frame_start
            sleep_time = FRAME_DELAY - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)
                
            if (frame_idx + 1) % FPS == 0:
                print(f"Gravado: {int((frame_idx + 1) / FPS)}s...", end="\r", flush=True)
                
    except KeyboardInterrupt:
        print("\nGravação cancelada via teclado.")
        
    print("\nGravação concluída. Salvando GIF...")
    beep_stop()
    
    if len(frames) > 0:
        print("Processando paleta de cores global para evitar piscadas...")
        first_frame_pal = frames[0].convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
        
        pal_frames = [first_frame_pal]
        for idx, f in enumerate(frames[1:]):
            f_pal = f.quantize(palette=first_frame_pal)
            pal_frames.append(f_pal)
            if (idx + 1) % FPS == 0:
                print(f"Processando frames: {int((idx + 1) / FPS)}s...", end="\r", flush=True)
                
        print("\nSalvando arquivo GIF...")
        pal_frames[0].save(
            output_path,
            save_all=True,
            append_images=pal_frames[1:],
            optimize=True,
            duration=int(FRAME_DELAY * 1000),
            loop=0
        )
        print(f"Sucesso! GIF salvo em: {output_path}")
        
        try:
            os.startfile(output_path)
        except Exception:
            pass
    else:
        print("Nenhum frame gravado.")

if __name__ == "__main__":
    main()
