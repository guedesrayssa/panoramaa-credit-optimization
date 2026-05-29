import os
import time
import ctypes
import winsound
import win32api
import win32con
from PIL import ImageGrab, Image, ImageDraw

# Configure DPI settings for 1:1 screen coordinates on Windows
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2) # PROCESS_PER_MONITOR_DPI_AWARE
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# Recording Settings
FPS = 12
FRAME_DELAY = 1.0 / FPS
MAX_DURATION = 30 # Maximum 30 seconds for detail zoom

# Zoom Box Parameters (centered on mouse)
ZOOM_W = 1500
ZOOM_H = 500
OUTPUT_WIDTH = 1500
OUTPUT_HEIGHT = 500

def beep_start():
    try:
        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except Exception:
        pass

def beep_stop():
    try:
        winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except Exception:
        pass

def main():
    output_dir = r"c:\Users\Inteli\Documents\G05\g05\assets"
    if not os.path.exists(output_dir):
        output_dir = r"c:\Users\Inteli\Documents\G05\g05"
        
    output_path = os.path.join(output_dir, "micro_animacoes.gif")
    
    print("=" * 60)
    print(" GRAVADOR DE ZOOM DO MOUSE (MICRO ANIMAÇÕES)")
    print("=" * 60)
    print(f"Área capturada: {ZOOM_W}x{ZOOM_H} | Saída ampliada: {OUTPUT_WIDTH}x{OUTPUT_HEIGHT}")
    print(f"Salvando em: {output_path}")
    print("Preparando gravação... Posicione o mouse sobre o elemento com animação.")
    
    # Countdown
    for i in range(3, 0, -1):
        print(f"Começando em {i}...")
        try:
            winsound.PlaySound("SystemDefault", winsound.SND_ALIAS | winsound.SND_ASYNC)
        except Exception:
            pass
        time.sleep(0.9)
        
    print("\n>>> GRAVANDO COM ZOOM! Siga o cursor para capturar animações. <<<")
    print("Pressione 'ESC' ou 'Q' para parar e salvar a gravação.")
    beep_start()
    
    frames = []
    max_frames = FPS * MAX_DURATION
    
    try:
        for frame_idx in range(max_frames):
            frame_start = time.time()
            
            # Check user escape/stop keys
            if (win32api.GetAsyncKeyState(win32con.VK_ESCAPE) & 0x8000) or \
               (win32api.GetAsyncKeyState(ord('Q')) & 0x8000):
                print("\nInterrupção manual detectada pelo usuário.")
                break
                
            # Get current mouse position
            mouse_x, mouse_y = win32api.GetCursorPos()
            
            # Capture whole screen
            screen_img = ImageGrab.grab()
            screen_w, screen_h = screen_img.size
            
            # Calculate bounding box centered around the mouse
            left = max(0, min(mouse_x - ZOOM_W // 2, screen_w - ZOOM_W))
            top = max(0, min(mouse_y - ZOOM_H // 2, screen_h - ZOOM_H))
            right = left + ZOOM_W
            bottom = top + ZOOM_H
            
            # Crop to the zoom area
            crop_box = (left, top, right, bottom)
            cropped_img = screen_img.crop(crop_box)
            
            # Resize to output size to generate a zoom/scale effect
            resized_img = cropped_img.resize((OUTPUT_WIDTH, OUTPUT_HEIGHT), Image.Resampling.LANCZOS)
            
            # Draw cursor in the center of the zoom area
            rgba_img = resized_img.convert('RGBA')
            overlay = Image.new('RGBA', rgba_img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            # Map mouse relative position in crop box to final output coordinates
            cursor_rel_x = mouse_x - left
            cursor_rel_y = mouse_y - top
            
            cursor_final_x = int(cursor_rel_x * (OUTPUT_WIDTH / ZOOM_W))
            cursor_final_y = int(cursor_rel_y * (OUTPUT_HEIGHT / ZOOM_H))
            
            # Yellow highlighter ring
            r_outer = 16
            draw.ellipse(
                [cursor_final_x - r_outer, cursor_final_y - r_outer, cursor_final_x + r_outer, cursor_final_y + r_outer],
                fill=(255, 255, 0, 60),
                outline=(255, 140, 0, 110),
                width=2
            )
            
            # Small white cursor circle
            r_inner = 3
            draw.ellipse(
                [cursor_final_x - r_inner, cursor_final_y - r_inner, cursor_final_x + r_inner, cursor_final_y + r_inner],
                fill=(255, 255, 255, 255),
                outline=(0, 0, 0, 255),
                width=1
            )
            
            # Combine image and overlay
            final_frame = Image.alpha_composite(rgba_img, overlay).convert('RGB')
            frames.append(final_frame)
            
            # Sleep to match FPS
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
        print("Processando paleta de cores global...")
        first_frame_pal = frames[0].convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
        
        pal_frames = [first_frame_pal]
        for idx, f in enumerate(frames[1:]):
            f_pal = f.quantize(palette=first_frame_pal)
            pal_frames.append(f_pal)
            if (idx + 1) % FPS == 0:
                print(f"Processando frames: {int((idx + 1) / FPS)}s...", end="\r", flush=True)
                
        print("\nSalvando arquivo GIF de zoom...")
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
