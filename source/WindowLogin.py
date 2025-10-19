# -*- coding: utf-8 -*-

import wx
from Inc import LoginHandler
from GUI import WindowSerial


class WindowLogin(wx.Frame):
    userNameInput = None
    passWordInput = None

    def __init__(self, parent, title):
        super(WindowLogin, self).__init__(parent, title=title, size=(350, 260))
        self.InitGUI()
        self.Center()
        self.Show()


    def InitGUI(self):
        panel = wx.Panel(self)
        titleText = wx.StaticText(panel, label="Please login!", pos=(125, 15))
        userName = wx.StaticText(panel, label="Enter Username:", pos=(25, 50))
        self.userNameInput = wx.TextCtrl(panel, pos=(140, 45), size=(150, 25))
        passWord = wx.StaticText(panel, label="Enter Password:", pos=(25, 100))
        self.passWordInput = wx.TextCtrl(panel, pos=(140, 95), size=(150, 25), style=wx.TE_PASSWORD)
        LoginButton = wx.Button(panel, pos=(140, 155), size=(150, 25), label="Login")
        LoginButton.Bind(wx.EVT_BUTTON, self.Login)

    def Login(self, event):
        Lh = LoginHandler.LoginHandler(self.userNameInput.GetValue(), self.passWordInput.GetValue())
        if Lh.ret == True:
            parent = "this"
            ws = WindowSerial.WindowSerial(None, "Enter serial", Lh.userID)
            ws.Show()
            self.Close()
        else:
            print("an error has occoured")