#ifndef APICLIENT_H
#define APICLIENT_H

#include <QObject>
#include <QNetworkAccessManager>
#include <QNetworkReply>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QHttpMultiPart>

class ApiClient : public QObject
{
    Q_OBJECT

public:
    explicit ApiClient(QObject *parent = nullptr);
    ~ApiClient();

    void setBaseUrl(const QString &url);
    
    void uploadPaper(const QString &filePath, const QString &title = "", 
                     const QString &authors = "", const QString &year = "");
    void listPapers();
    void getPaper(int paperId);
    void updatePaper(int paperId, const QString &title, 
                     const QString &authors, const QString &year);
    void deletePaper(int paperId);
    
    void generateNote(int paperId);
    void getNote(int paperId);
    void saveNote(int paperId, const QString &noteContent);
    void updateNote(int paperId, const QString &noteContent);
    void deleteNote(int paperId);
    
    void chat(const QString &message, const QJsonArray &history);
    void semanticSearch(const QString &query, int topK = 5);

signals:
    void uploadPaperFinished(const QJsonObject &result);
    void listPapersFinished(const QJsonArray &papers);
    void getPaperFinished(const QJsonObject &paper);
    void updatePaperFinished(const QJsonObject &paper);
    void deletePaperFinished(const QJsonObject &result);
    
    void generateNoteFinished(const QJsonObject &result);
    void getNoteFinished(const QJsonObject &result);
    void saveNoteFinished(const QJsonObject &result);
    void updateNoteFinished(const QJsonObject &result);
    void deleteNoteFinished(const QJsonObject &result);
    
    void chatFinished(const QJsonObject &result);
    void semanticSearchFinished(const QJsonArray &results);
    
    void errorOccurred(const QString &error);

private slots:
    void onReplyFinished(QNetworkReply *reply);

private:
    QNetworkAccessManager *m_networkManager;
    QString m_baseUrl;
    
    void handleReply(QNetworkReply *reply, const QString &requestType);
};

#endif // APICLIENT_H
