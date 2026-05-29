import os
from PIL import Image, ImageSequence

def main():
    gif_path = r"c:\Users\Inteli\Documents\G05\g05\assets\fluxo_gravado.gif"
    if not os.path.exists(gif_path):
        print(f"Erro: Arquivo não encontrado em {gif_path}")
        return
        
    print(f"Abrindo GIF existente: {gif_path}")
    im = Image.open(gif_path)
    
    # Obter informações originais
    duration = im.info.get('duration', 83)
    loop = im.info.get('loop', 0)
    
    frames = []
    print("Recortando frames...")
    for frame in ImageSequence.Iterator(im):
        w, h = frame.size
        # Recorta 50 pixels da parte de baixo
        cropped = frame.crop((0, 0, w, h - 50))
        # Redimensiona de volta para 1920x1080 para manter a resolução do vídeo
        resized = cropped.resize((w, h), Image.Resampling.LANCZOS)
        frames.append(resized.convert('RGB'))
        
    print("Processando paleta adaptativa...")
    first_frame_pal = frames[0].convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
    pal_frames = [first_frame_pal]
    for f in frames[1:]:
        pal_frames.append(f.quantize(palette=first_frame_pal))
        
    print("Salvando arquivo GIF recortado...")
    pal_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pal_frames[1:],
        optimize=True,
        duration=duration,
        loop=loop
    )
    print("Sucesso! GIF recortado e salvo.")

if __name__ == "__main__":
    main()
