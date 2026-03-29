#include "apiclient.h"
#include <QFile>
#include <QFileInfo>
#include <QUrlQuery>
#include <QDebug>

ApiClient::ApiClient(QObject *parent)
    : QObject(parent)
    , m_networkManager(new QNetworkAccessManager(this))
    , m_baseUrl("http://localhost:8000")
{
    connect(m_networkManager, &QNetworkAccessManager::finished,
            this, &ApiClient::onReplyFinished);
}

ApiClient::~ApiClient()
{
}

void ApiClient::setBaseUrl(const QString &url)
{
    m_baseUrl = url;
}

void ApiClient::uploadPaper(const QString &filePath, const QString &title,
                            const QString &authors, const QString &year)
{
    QFile *file = new QFile(filePath);
    if (!file->open(QIODevice::ReadOnly)) {
        emit errorOccurred("无法打开文件: " + filePath);
        delete file;
        return;
    }

    QHttpMultiPart *multiPart = new QHttpMultiPart(QHttpMultiPart::FormDataType);

    QHttpPart filePart;
    filePart.setHeader(QNetworkRequest::ContentTypeHeader, QVariant("application/pdf"));
    filePart.setHeader(QNetworkRequest::ContentDispositionHeader,
                       QVariant("form-data; name=\"file\"; filename=\"" + QFileInfo(filePath).fileName() + "\""));
    filePart.setBodyDevice(file);
    file->setParent(multiPart);
    multiPart->append(filePart);

    if (!title.isEmpty()) {
        QHttpPart titlePart;
        titlePart.setHeader(QNetworkRequest::ContentDispositionHeader, QVariant("form-data; name=\"title\""));
        titlePart.setBody(title.toUtf8());
        multiPart->append(titlePart);
    }

    if (!authors.isEmpty()) {
        QHttpPart authorsPart;
        authorsPart.setHeader(QNetworkRequest::ContentDispositionHeader, QVariant("form-data; name=\"authors\""));
        authorsPart.setBody(authors.toUtf8());
        multiPart->append(authorsPart);
    }

    if (!year.isEmpty()) {
        QHttpPart yearPart;
        yearPart.setHeader(QNetworkRequest::ContentDispositionHeader, QVariant("form-data; name=\"year\""));
        yearPart.setBody(year.toUtf8());
        multiPart->append(yearPart);
    }

    QUrl url(m_baseUrl + "/api/papers/upload");
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->post(request, multiPart);
    multiPart->setParent(reply);
    reply->setProperty("requestType", "uploadPaper");
}

void ApiClient::listPapers()
{
    QUrl url(m_baseUrl + "/api/papers/");
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->get(request);
    reply->setProperty("requestType", "listPapers");
}

void ApiClient::getPaper(int paperId)
{
    QUrl url(m_baseUrl + "/api/papers/" + QString::number(paperId));
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->get(request);
    reply->setProperty("requestType", "getPaper");
}

void ApiClient::updatePaper(int paperId, const QString &title,
                            const QString &authors, const QString &year)
{
    QUrlQuery query;
    if (!title.isEmpty()) query.addQueryItem("title", title);
    if (!authors.isEmpty()) query.addQueryItem("authors", authors);
    if (!year.isEmpty()) query.addQueryItem("year", year);
    
    QUrl url(m_baseUrl + "/api/papers/" + QString::number(paperId));
    url.setQuery(query);
    
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->put(request, QByteArray());
    reply->setProperty("requestType", "updatePaper");
}

void ApiClient::deletePaper(int paperId)
{
    QUrl url(m_baseUrl + "/api/papers/" + QString::number(paperId));
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->deleteResource(request);
    reply->setProperty("requestType", "deletePaper");
}

void ApiClient::generateNote(int paperId)
{
    QUrl url(m_baseUrl + "/api/notes/generate");
    QNetworkRequest request(url);
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    
    QJsonObject json;
    json["paper_id"] = paperId;
    QJsonDocument doc(json);
    
    QNetworkReply *reply = m_networkManager->post(request, doc.toJson());
    reply->setProperty("requestType", "generateNote");
}

void ApiClient::getNote(int paperId)
{
    QUrl url(m_baseUrl + "/api/notes/" + QString::number(paperId));
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->get(request);
    reply->setProperty("requestType", "getNote");
}

void ApiClient::saveNote(int paperId, const QString &noteContent)
{
    QUrl url(m_baseUrl + "/api/notes/" + QString::number(paperId) + "/save");
    QNetworkRequest request(url);
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    
    QJsonObject json;
    json["note_content"] = noteContent;
    QJsonDocument doc(json);
    
    QNetworkReply *reply = m_networkManager->post(request, doc.toJson());
    reply->setProperty("requestType", "saveNote");
}

void ApiClient::updateNote(int paperId, const QString &noteContent)
{
    QUrl url(m_baseUrl + "/api/notes/" + QString::number(paperId));
    QNetworkRequest request(url);
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    
    QJsonObject json;
    json["note_content"] = noteContent;
    QJsonDocument doc(json);
    
    QNetworkReply *reply = m_networkManager->put(request, doc.toJson());
    reply->setProperty("requestType", "updateNote");
}

void ApiClient::deleteNote(int paperId)
{
    QUrl url(m_baseUrl + "/api/notes/" + QString::number(paperId));
    QNetworkRequest request(url);
    
    QNetworkReply *reply = m_networkManager->deleteResource(request);
    reply->setProperty("requestType", "deleteNote");
}

void ApiClient::chat(const QString &message, const QJsonArray &history)
{
    QUrl url(m_baseUrl + "/api/chat/");
    QNetworkRequest request(url);
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    
    QJsonObject json;
    json["session_id"] = "default_session";
    json["message"] = message;
    QJsonDocument doc(json);
    
    QNetworkReply *reply = m_networkManager->post(request, doc.toJson());
    reply->setProperty("requestType", "chat");
}

void ApiClient::semanticSearch(const QString &query, int topK)
{
    QUrl url(m_baseUrl + "/api/search");
    QNetworkRequest request(url);
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    
    QJsonObject json;
    json["query"] = query;
    json["top_k"] = topK;
    QJsonDocument doc(json);
    
    QNetworkReply *reply = m_networkManager->post(request, doc.toJson());
    reply->setProperty("requestType", "semanticSearch");
}

void ApiClient::onReplyFinished(QNetworkReply *reply)
{
    QString requestType = reply->property("requestType").toString();
    
    if (reply->error() != QNetworkReply::NoError) {
        emit errorOccurred("网络错误: " + reply->errorString());
        reply->deleteLater();
        return;
    }
    
    QByteArray data = reply->readAll();
    QJsonDocument doc = QJsonDocument::fromJson(data);
    
    if (requestType == "uploadPaper") {
        emit uploadPaperFinished(doc.object());
    } else if (requestType == "listPapers") {
        emit listPapersFinished(doc.array());
    } else if (requestType == "getPaper") {
        emit getPaperFinished(doc.object());
    } else if (requestType == "updatePaper") {
        emit updatePaperFinished(doc.object());
    } else if (requestType == "deletePaper") {
        emit deletePaperFinished(doc.object());
    } else if (requestType == "generateNote") {
        emit generateNoteFinished(doc.object());
    } else if (requestType == "getNote") {
        emit getNoteFinished(doc.object());
    } else if (requestType == "saveNote") {
        emit saveNoteFinished(doc.object());
    } else if (requestType == "updateNote") {
        emit updateNoteFinished(doc.object());
    } else if (requestType == "deleteNote") {
        emit deleteNoteFinished(doc.object());
    } else if (requestType == "chat") {
        emit chatFinished(doc.object());
    } else if (requestType == "semanticSearch") {
        emit semanticSearchFinished(doc.array());
    }
    
    reply->deleteLater();
}
