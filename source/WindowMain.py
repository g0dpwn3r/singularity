import wx
from . import CompressFiles
from . import DecompressFiles

class WindowMain(wx.Frame):
    inPath = ""
    outPath = ""

    def __init__(self, parent, title):
        super(WindowMain, self).__init__(parent, title=title, size=(680, 540))
        self.InitGUI()
        self.Center()
        self.Show()

    def InitGUI(self):
        panel = wx.Panel(self)
        infileButton = wx.Button(panel, pos=(125, 50), size=(150, 25), label="Input File/folder")
        outfileButton = wx.Button(panel, pos=(420, 50), size=(150, 25), label="Output File/folder")
        consolText = wx.TextCtrl(panel, pos=(50, 150), size=(585, 285))
        CompressButton = wx.Button(panel, pos=(125, 450), size=(150, 25), label="Compress files")
        DecompressButton = wx.Button(panel, pos=(420, 450), size=(150, 25), label="Decompress files ")

        infileButton.Bind(wx.EVT_BUTTON, self.InfileDialog)
        outfileButton.Bind(wx.EVT_BUTTON, self.OutfileDialog)
        CompressButton.Bind(wx.EVT_BUTTON, self.Compress)
        DecompressButton.Bind(wx.EVT_BUTTON, self.Decompress)

    def InfileDialog(self, event):
        with wx.FileDialog(self, "Open video file",
                           style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as fileDialog:
            if fileDialog.ShowModal() == wx.ID_CANCEL:
                return
            pathname = fileDialog.GetDirectory()
            self.inPath = pathname

    def OutfileDialog(self, event):
            with wx.FileDialog(self, "Save cvs file", wildcard="cvs files (*.cvs)|*.cvs",
                               style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT) as fileDialog:
                if fileDialog.ShowModal() == wx.ID_CANCEL:
                    return

                pathname = fileDialog.GetDirectory()
                self.outPath = pathname

    def Compress(self, event):
        print(self.inPath)
        c = CompressFiles.CompressFiles(self.inPath + "/", self.outPath + "/", False)

    def Decompress(self, event):
        d = DecompressFiles.DecompressFiles(self.outPath + "/", self.outPath + "/" , False)
