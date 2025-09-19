from datetime import datetime
from customtkinter import *
from PIL import Image, ImageTk, ImageSequence
from threading import Thread
from yt_dlp import YoutubeDL
from tkinter import messagebox



def loading_screen(frame_idx):
    
    n = frame_idx
    loading_frame.place(relx=0, rely=0)
    if loading:  
        
        gif_label.configure(text=f"loading {'.'*n}")
        
        n = (n + 1) % 4 
        win.after(500, loading_screen, n)
    else:
        gif_label.configure(text="")
        loading_frame.place_forget() 


def downloading_screen(index):
    
    n = index
    downloading_frame.place(relx=0, rely=0)
    if loading:

        downloading_label.configure(text=f"Downloading {'.'*n}")
        
        n = (n + 1) % 4
        win.after(500, downloading_screen, n)
    else:
        downloading_label.configure(text="")
        downloading_frame.place_forget() 


def check_res():
    global loading, loading_frame
    
    loading = True
    loading_screen(0)

    
    if download_type.get() == 0:
        # Code to get music res
        return
    elif download_type.get() == 1:
        # Code to get video res
        return
    
    loading = False


def search_link():
    global link, loading, yt_info, audio_resolutions, video_resolutions, audio_streams, video_streams

    loading = True

    link = link_entry.get()
    if link.startswith("https://www.youtube.com/watch?v=") or link.startswith("https://youtu.be/"):
        loading_screen(0)

        try:
            ydl_opts = {}
            with YoutubeDL(ydl_opts) as ydl:
                yt_info = ydl.extract_info(link, download=False)
            
            title = yt_info.get('title', 'Unknown')
            author = yt_info.get('uploader', 'Unknown')
            length = yt_info.get('duration', 0)
            minutes, seconds = divmod(length, 60)
            likes = yt_info.get('like_count', 'N/A')
            

            upload_date = yt_info.get('upload_date', 'Unknown')
            if upload_date != 'Unknown':
                upload_date = datetime.strptime(upload_date, "%Y%m%d").strftime("%Y-%m-%d")


            
            
            audio_streams = [stream for stream in yt_info['formats']
                             if stream.get('vcodec') == 'none' and stream.get('resolution') == 'audio only' and stream['ext'] == 'm4a']

            video_streams = [stream for stream in yt_info['formats']
                             if stream.get('vcodec') and stream.get('acodec') == "none" and stream['ext'] == 'mp4']

            
            

            audio_resolutions.clear()
            video_resolutions.clear()

            if not audio_streams:
                audio_resolutions.append("NONE")
            else:
                
                audio_resolutions.extend(sorted({f"{s['abr']} kbps" for s in audio_streams}, reverse=True))

            if not video_streams:
                video_resolutions.append("NONE")
            else:
                
                unique_resolutions = {(f"{s['height']}p - {s['vcodec']}", s['height']) for s in video_streams}
                video_resolutions.extend(sorted(unique_resolutions, key=lambda x: x[1], reverse=True))
                video_resolutions = [res[0] for res in video_resolutions]


            

            title_label.configure(text=title)
            author_label.configure(text=f"author: {author}")
            length_label.configure(text=f"time: {minutes}:{seconds}")
            likes_label.configure(text=f"likes: {likes}")
            date_label.configure(text=f"date: {upload_date}")

            music_option.configure(state="normal")
            video_option.configure(state="normal")
            download_button.configure(state="normal")

            download_type.set(0)
            res_combobox.configure(values=audio_resolutions)
            download_res.set(audio_resolutions[0])

            detail_layout.configure(fg_color='green')

            download_layout.pack(pady=10)


        
        except Exception as e:
            messagebox.showerror("An Error Occurred", str(e))
        
    else:
        messagebox.showwarning("Wrong URL", "Please enter a valid YouTube URL")
    loading = False



def download():
    global audio_streams, video_streams, loading

    download_type_selected = download_type.get()
    selected_resolution = download_res.get()
    download_location = filedialog.askdirectory()

    if not download_location:
        messagebox.showinfo("No Folder Selected", "Please select a download location.")
        return
    
    loading = True
    downloading_screen(0)

    ydl_opts = {
        'outtmpl': f"{download_location}/%(title)s.%(ext)s",
        'format': 'bestaudio/best' if download_type_selected == 0 else 'bestvideo+bestaudio'
    }

    if download_type_selected == 0: 
        try:
            
            selected_bitrate = selected_resolution.split(" ")[0]
            print(selected_bitrate)

            
            audio_stream = next((s for s in audio_streams if str(s['abr']) == selected_bitrate), None)

            if audio_stream:
                ydl_opts['format'] = audio_stream['format_id']
            else:
                messagebox.showerror("Error", "Selected audio bitrate not available.")
                return

            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([link])
            messagebox.showinfo("Download Complete", "Audio download finished!")

        except Exception as e:
            messagebox.showerror("Download Error", str(e))

    elif download_type_selected == 1: 
        try:
            
            resolution, codec = selected_resolution.split(" - ")
            resolution = int(resolution.replace("p", ""))

            
            video_stream = next((s for s in video_streams if s['height'] == resolution and s['vcodec'] == codec), None)

            if video_stream:
                ydl_opts['format'] = f"{video_stream['format_id']}+bestaudio"
            else:
                messagebox.showerror("Error", "Selected video resolution and codec not available.")
                return

            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([link])
            messagebox.showinfo("Download Complete", "Video download finished!")

        except Exception as e:
            messagebox.showerror("Download Error", str(e))
    loading = False


"""
def download():
    global loading

    loading = True
    downloading_screen(0)

    type_value = download_type.get()
    res_value = download_res.get()

    try:
        if type_value == 0 and audio_resolutions[0] != 'NONE':  # Audio
            stream = next(filter(lambda s: f"{s['abr']}" == res_value, audio_streams), None)
        elif type_value == 1 and video_resolutions[0] != 'NONE':  # Video
            stream = next(filter(lambda s: f"{s['height']}p" == res_value, video_streams), None)


        else:
            messagebox.showwarning("No Resolution", "There is no resolution for the given output media type!")
            loading = False
            return
        
        

        if stream:
            ydl_opts = {'format': stream['format_id'],
                        'outtmpl': os.path.join('downloaded media', '%(title)s.%(ext)s')}
            os.makedirs("downloaded media", exist_ok=True)
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([link])

            messagebox.showinfo(None, "Download Complete!")

        else:
            messagebox.showerror("Error", "Could not find selected resolution")

    except Exception as e:
        messagebox.showerror("An Error Occurred", str(e))
    
    loading = False
"""

def start_thread_search():
    t1 = Thread(target=search_link)
    t1.start()


def change_type_video():
    download_type.set(1)
    res_combobox.configure(values=video_resolutions)
    download_res.set(video_resolutions[0])


def change_type_music():
    download_type.set(0)
    res_combobox.configure(values=audio_resolutions)
    download_res.set(audio_resolutions[0])


def start_thread_download():
    t1 = Thread(target=download)
    t1.start()



title_font = ('Comic Sans Ms', 29, 'bold')
link_font = ('Comic Sans Ms', 18)
search_button_font = ('Comic Sans Ms', 19)
info_font = ('Comic Sans Ms', 20, 'bold')
type_font = ('Comic Sans Ms', 19, 'bold')
download_font = ('Comic Sans Ms', 32)
downloading_font = ('Comic Sans Ms', 45)






loading = False
audio_resolutions = []
video_resolutions = []

set_default_color_theme("green")  # Themes: "blue" (standard), "green", "dark-blue"
win = CTk(fg_color="#ff2f2b")


win.geometry("680x650")
win.title("Youtube Downloader")
win.resizable(False,False)



title = CTkLabel(win, text="Youtube Downloader\nBy Siavash", font=title_font)
title.pack()


search_layout = CTkFrame(win, fg_color="transparent",width=500, height=125)
detail_layout = CTkFrame(win, fg_color="transparent", width=500, height=320)
options_layout = CTkFrame(win, fg_color="purple",width=500, height=125)
download_layout = CTkFrame(win, fg_color="transparent",width=500, height=125)



link_entry = CTkEntry(search_layout, font=link_font, width=490, placeholder_text="https://www.youtube.com/watch?v=")
search_button = CTkButton(search_layout, text="Search", font=search_button_font, width=120, height=40, command=start_thread_search)

link_entry.pack()
search_button.pack()




title_label = CTkLabel(detail_layout, font=info_font, text="")
author_label = CTkLabel(detail_layout, font=info_font, text="")
length_label = CTkLabel(detail_layout, font=info_font, text="")
likes_label = CTkLabel(detail_layout, font=info_font, text="")
date_label = CTkLabel(detail_layout, font=info_font, text="")

title_label.grid(row=0,column=0, columnspan=2, padx=25, pady=20)
author_label.grid(row=1,column=0, padx=25, pady=10)
length_label.grid(row=1,column=1, padx=25, pady=10)
likes_label.grid(row=2,column=0, padx=25, pady=10)
date_label.grid(row=2,column=1, padx=25, pady=10)





download_type = IntVar(value=-1)
download_res = StringVar(value="---")

music_option = CTkRadioButton(options_layout, text="Music",
                              variable=download_type, value=0, command=change_type_music, font=type_font)

video_option = CTkRadioButton(options_layout, text="Video",
                               variable=download_type, value=1, command=change_type_video, font=type_font)

res_combobox = CTkComboBox(options_layout, values=[], font=type_font, variable=download_res, width=250)

music_option.grid(row=0, column=0,padx=50,pady=5)
video_option.grid(row=1, column=0,padx=50,pady=5)
res_combobox.grid(row=0,rowspan=2, column=1,padx=50,pady=5)


download_button = CTkButton(download_layout, text="Download", font=download_font, width=300, height=40, command=start_thread_download)
download_button.pack()


music_option.configure(state="disabled")
video_option.configure(state="disabled")
download_button.configure(state="disabled")


loading_frame = CTkFrame(win, width=680, height=650, fg_color="black", bg_color="black")
gif_label = CTkLabel(loading_frame, text="", font=downloading_font, text_color='white')
gif_label.place(relx=0.5,rely=0.5, anchor=CENTER)

downloading_frame = CTkFrame(win, width=680, height=650, fg_color="black", bg_color="black")
downloading_label = CTkLabel(downloading_frame, text="", font=downloading_font, text_color='white')
downloading_label.place(relx=0.5,rely=0.5, anchor=CENTER)


search_layout.pack(pady=10)
detail_layout.pack(pady=10)
options_layout.pack(pady=25)
win.mainloop()
