from fpdf import FPDF
import os

class PDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(0, 10, 'Audio to Image Converter: Docker Guide', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def create_pdf(output_path):
    pdf = PDF()
    pdf.add_page()
    
    # Title
    pdf.set_font("helvetica", 'B', 20)
    pdf.cell(0, 10, "Understanding Docker for GUI Applications", ln=True)
    pdf.ln(5)
    
    # Body Standard
    pdf.set_font("helvetica", size=12)
    text_intro = (
        "Docker is an incredible tool that packages code into an isolated "
        "container, perfectly guaranteeing it will run the exactly same way "
        "regardless of whether you are on Windows, Mac, or Linux.\n\n"
        "However, standard Docker containers do not have 'screens'. They are "
        "headless environments usually meant for web servers or background tasks. "
        "Because our Audio to Image Converter uses a Graphical User Interface (GUI) "
        "built with Tkinter, the Docker container needs a way to 'draw' the app "
        "onto your actual physical monitor."
    )
    pdf.multi_cell(0, 8, text_intro)
    pdf.ln(5)
    
    # Section Header
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "How X11 Forwarding Works", ln=True)
    pdf.set_font("helvetica", size=12)
    
    text_x11 = (
        "To solve the headless problem, Linux systems use an architecture "
        "called 'X11' (or X-Server). It works by splitting graphics into a "
        "Client (the application trying to draw) and a Server (the monitor "
        "displaying the drawings).\n\n"
        "When our Docker container runs, it acts as the Client. We pass an "
        "Environment Variable called 'DISPLAY' into the container, telling "
        "it exactly where your host computer's X-Server is. The container "
        "then streams the visual data securely out of the isolated environment "
        "and right onto your Windows, Mac, or Linux screen."
    )
    pdf.multi_cell(0, 8, text_x11)
    pdf.ln(5)
    
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "Step-by-Step Guide for Windows", ln=True)
    pdf.set_font("helvetica", size=12)
    
    text_windows = (
        "Windows does not come with an X-Server by default. You must install "
        "third-party software to catch the graphics stream from Docker.\n\n"
        "1. Install VcXsrv (XLaunch): Download from sourceforge.net/projects/vcxsrv.\n"
        "2. Launch XLaunch: Select 'Multiple windows' and specify 'Start no client'.\n"
        "3. Critical Step: Check the box 'Disable access control'. Without this, "
        "your Windows firewall will block the Docker container from talking to the screen!\n"
        "4. Run the App: Open your command line and double click 'run_docker.bat'. "
        "It will detect your display, build the isolated Python environment, and "
        "the application will magically appear!"
    )
    pdf.multi_cell(0, 8, text_windows)
    pdf.ln(5)
    
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "Step-by-Step for Mac and Linux", ln=True)
    pdf.set_font("helvetica", size=12)
    
    text_nix = (
        "Linux runs X11 natively, while Mac uses an implementation called XQuartz.\n\n"
        "1. Mac Users Only: Install XQuartz, open its settings, go to the Security tab, "
        "and check 'Allow connections from network clients'.\n"
        "2. Both: Open your terminal at the project directory.\n"
        "3. Both: Type 'chmod +x run_docker.sh' to make the script executable.\n"
        "4. Both: Type './run_docker.sh' to launch.\n\n"
        "The script automatically runs 'xhost +local:docker' to grant the container "
        "permission to draw on your current screen layout."
    )
    pdf.multi_cell(0, 8, text_nix)
    pdf.ln(5)
    
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "How files are saved (Data Mounting)", ln=True)
    pdf.set_font("helvetica", size=12)
    
    text_files = (
        "Because Docker containers are isolated, if you saved an image inside the "
        "Docker container, it would vanish forever when the app closes!\n\n"
        "To prevent lost files, the 'run_docker' scripts create a folder called 'data' "
        "on your host machine. They use a feature called 'Volume Mounting' (-v flag) "
        "to trick the Docker container into treating your host machine's 'data' folder "
        "as the container's '/app/data' folder.\n\n"
        "Therefore, when reading or saving images inside the Docker GUI, ALWAYS save "
        "them to the 'data' folder so they actually end up safely on your computer."
    )
    pdf.multi_cell(0, 8, text_files)
    pdf.ln(5)
    
    pdf.output(output_path)
    print(f"PDF successfully generated at: {output_path}")

if __name__ == "__main__":
    pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Docker_GUI_Guide.pdf")
    create_pdf(pdf_path)
