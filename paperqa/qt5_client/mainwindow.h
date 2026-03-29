#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include <QJsonArray>
#include "apiclient.h"

QT_BEGIN_NAMESPACE
namespace Ui { class MainWindow; }
QT_END_NAMESPACE

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

private slots:
    void on_btnSelectPdf_clicked();
    void on_btnUploadPaper_clicked();
    void on_btnListPapers_clicked();
    void on_btnLoadPaperInfo_clicked();
    void on_btnUpdatePaper_clicked();
    void on_btnDeletePaper_clicked();
    
    void on_btnGenerateNote_clicked();
    void on_btnGetNote_clicked();
    void on_btnSaveNote_clicked();
    void on_btnUpdateNote_clicked();
    void on_btnDeleteNote_clicked();
    
    void on_btnSendMessage_clicked();
    void on_btnSemanticSearch_clicked();
    
    void onUploadPaperFinished(const QJsonObject &result);
    void onListPapersFinished(const QJsonArray &papers);
    void onGetPaperFinished(const QJsonObject &paper);
    void onUpdatePaperFinished(const QJsonObject &paper);
    void onDeletePaperFinished(const QJsonObject &result);
    
    void onGenerateNoteFinished(const QJsonObject &result);
    void onGetNoteFinished(const QJsonObject &result);
    void onSaveNoteFinished(const QJsonObject &result);
    void onUpdateNoteFinished(const QJsonObject &result);
    void onDeleteNoteFinished(const QJsonObject &result);
    
    void onChatFinished(const QJsonObject &result);
    void onSemanticSearchFinished(const QJsonArray &results);
    
    void onErrorOccurred(const QString &error);

private:
    Ui::MainWindow *ui;
    ApiClient *m_apiClient;
    QString m_selectedPdfPath;
    QJsonArray m_chatHistory;
    
    void showMessage(const QString &message, bool isError = false);
};

#endif // MAINWINDOW_H
