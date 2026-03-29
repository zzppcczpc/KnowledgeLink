#include "mainwindow.h"
#include "ui_mainwindow.h"
#include <QFileDialog>
#include <QMessageBox>
#include <QJsonObject>
#include <QJsonDocument>

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
    , m_apiClient(new ApiClient(this))
{
    ui->setupUi(this);
    
    setWindowTitle("PaperQA - 论文智能阅读与知识管理系统");
    
    connect(m_apiClient, &ApiClient::uploadPaperFinished, this, &MainWindow::onUploadPaperFinished);
    connect(m_apiClient, &ApiClient::listPapersFinished, this, &MainWindow::onListPapersFinished);
    connect(m_apiClient, &ApiClient::getPaperFinished, this, &MainWindow::onGetPaperFinished);
    connect(m_apiClient, &ApiClient::updatePaperFinished, this, &MainWindow::onUpdatePaperFinished);
    connect(m_apiClient, &ApiClient::deletePaperFinished, this, &MainWindow::onDeletePaperFinished);
    
    connect(m_apiClient, &ApiClient::generateNoteFinished, this, &MainWindow::onGenerateNoteFinished);
    connect(m_apiClient, &ApiClient::getNoteFinished, this, &MainWindow::onGetNoteFinished);
    connect(m_apiClient, &ApiClient::saveNoteFinished, this, &MainWindow::onSaveNoteFinished);
    connect(m_apiClient, &ApiClient::updateNoteFinished, this, &MainWindow::onUpdateNoteFinished);
    connect(m_apiClient, &ApiClient::deleteNoteFinished, this, &MainWindow::onDeleteNoteFinished);
    
    connect(m_apiClient, &ApiClient::chatFinished, this, &MainWindow::onChatFinished);
    connect(m_apiClient, &ApiClient::semanticSearchFinished, this, &MainWindow::onSemanticSearchFinished);
    
    connect(m_apiClient, &ApiClient::errorOccurred, this, &MainWindow::onErrorOccurred);
}

MainWindow::~MainWindow()
{
    delete ui;
}

void MainWindow::on_btnSelectPdf_clicked()
{
    QString filePath = QFileDialog::getOpenFileName(this, "选择 PDF 文件", "", "PDF Files (*.pdf)");
    if (!filePath.isEmpty()) {
        m_selectedPdfPath = filePath;
        ui->lineEditPdfPath->setText(filePath);
    }
}

void MainWindow::on_btnUploadPaper_clicked()
{
    if (m_selectedPdfPath.isEmpty()) {
        showMessage("请先选择 PDF 文件", true);
        return;
    }
    
    QString title = ui->lineEditPaperTitle->text().trimmed();
    QString authors = ui->lineEditPaperAuthors->text().trimmed();
    QString year = ui->lineEditPaperYear->text().trimmed();
    
    showMessage("上传中...");
    m_apiClient->uploadPaper(m_selectedPdfPath, title, authors, year);
}

void MainWindow::on_btnListPapers_clicked()
{
    showMessage("加载中...");
    m_apiClient->listPapers();
}

void MainWindow::on_btnLoadPaperInfo_clicked()
{
    int paperId = ui->spinBoxEditPaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    showMessage("加载中...");
    m_apiClient->getPaper(paperId);
}

void MainWindow::on_btnUpdatePaper_clicked()
{
    int paperId = ui->spinBoxEditPaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    QString title = ui->lineEditEditPaperTitle->text().trimmed();
    QString authors = ui->lineEditEditPaperAuthors->text().trimmed();
    QString year = ui->lineEditEditPaperYear->text().trimmed();
    
    if (title.isEmpty() && authors.isEmpty() && year.isEmpty()) {
        showMessage("请至少修改一个字段", true);
        return;
    }
    
    showMessage("更新中...");
    m_apiClient->updatePaper(paperId, title, authors, year);
}

void MainWindow::on_btnDeletePaper_clicked()
{
    int paperId = ui->spinBoxDeletePaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    QMessageBox::StandardButton reply;
    reply = QMessageBox::question(this, "确认删除", 
                                  QString("确定要删除论文 ID %1 吗？\n\n此操作将删除：\n- PDF 文件\n- 笔记文件\n- 向量索引\n- 数据库记录\n\n此操作不可恢复！").arg(paperId),
                                  QMessageBox::Yes | QMessageBox::No);
    
    if (reply == QMessageBox::Yes) {
        showMessage("删除中...");
        m_apiClient->deletePaper(paperId);
    }
}

void MainWindow::on_btnGenerateNote_clicked()
{
    int paperId = ui->spinBoxNotePaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    showMessage("生成笔记中，请稍候...");
    m_apiClient->generateNote(paperId);
}

void MainWindow::on_btnGetNote_clicked()
{
    int paperId = ui->spinBoxNotePaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    showMessage("加载中...");
    m_apiClient->getNote(paperId);
}

void MainWindow::on_btnSaveNote_clicked()
{
    int paperId = ui->spinBoxNotePaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    QString noteContent = ui->textEditNoteContent->toPlainText().trimmed();
    if (noteContent.isEmpty()) {
        showMessage("笔记内容不能为空", true);
        return;
    }
    
    showMessage("保存中...");
    m_apiClient->saveNote(paperId, noteContent);
}

void MainWindow::on_btnUpdateNote_clicked()
{
    int paperId = ui->spinBoxNotePaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    QString noteContent = ui->textEditNoteContent->toPlainText().trimmed();
    if (noteContent.isEmpty()) {
        showMessage("笔记内容不能为空", true);
        return;
    }
    
    showMessage("更新中...");
    m_apiClient->updateNote(paperId, noteContent);
}

void MainWindow::on_btnDeleteNote_clicked()
{
    int paperId = ui->spinBoxNotePaperId->value();
    if (paperId <= 0) {
        showMessage("请输入有效的论文 ID", true);
        return;
    }
    
    QMessageBox::StandardButton reply;
    reply = QMessageBox::question(this, "确认删除", 
                                  QString("确定要删除论文 ID %1 的笔记吗？\n\n此操作将删除：\n- 笔记文件\n- 向量索引\n\n论文本身将保留\n此操作不可恢复！").arg(paperId),
                                  QMessageBox::Yes | QMessageBox::No);
    
    if (reply == QMessageBox::Yes) {
        showMessage("删除中...");
        m_apiClient->deleteNote(paperId);
    }
}

void MainWindow::on_btnSendMessage_clicked()
{
    QString message = ui->lineEditChatInput->text().trimmed();
    if (message.isEmpty()) {
        showMessage("请输入问题", true);
        return;
    }
    
    ui->textEditChatHistory->append("<b>你:</b> " + message);
    ui->lineEditChatInput->clear();
    
    showMessage("思考中...");
    m_apiClient->chat(message, m_chatHistory);
}

void MainWindow::on_btnSemanticSearch_clicked()
{
    QString query = ui->lineEditSearchQuery->text().trimmed();
    if (query.isEmpty()) {
        showMessage("请输入搜索关键词", true);
        return;
    }
    
    int topK = ui->spinBoxSearchTopK->value();
    
    showMessage("搜索中...");
    m_apiClient->semanticSearch(query, topK);
}

void MainWindow::onUploadPaperFinished(const QJsonObject &result)
{
    int id = result["id"].toInt();
    QString title = result["title"].toString();
    QString authors = result["authors"].toString("未知");
    QString year = result["year"].toVariant().toString();
    QString summary = result["summary"].toString("无");
    
    QString message = QString("✅ 论文上传成功！\n\nID: %1\n标题: %2\n作者: %3\n年份: %4\n\n摘要:\n%5")
                      .arg(id).arg(title).arg(authors).arg(year).arg(summary);
    showMessage(message);
    
    ui->lineEditPdfPath->clear();
    ui->lineEditPaperTitle->clear();
    ui->lineEditPaperAuthors->clear();
    ui->lineEditPaperYear->clear();
    m_selectedPdfPath.clear();
}

void MainWindow::onListPapersFinished(const QJsonArray &papers)
{
    if (papers.isEmpty()) {
        showMessage("暂无论文，请先上传");
        return;
    }
    
    QString message = QString("找到 %1 篇论文：\n\n").arg(papers.size());
    for (int i = 0; i < papers.size(); ++i) {
        QJsonObject paper = papers[i].toObject();
        message += QString("%1. [ID: %2]\n   标题: %3\n   作者: %4\n   年份: %5\n\n")
                   .arg(i + 1)
                   .arg(paper["id"].toInt())
                   .arg(paper["title"].toString())
                   .arg(paper["authors"].toString("未知"))
                   .arg(paper["year"].toVariant().toString());
    }
    showMessage(message);
}

void MainWindow::onGetPaperFinished(const QJsonObject &paper)
{
    ui->lineEditEditPaperTitle->setText(paper["title"].toString());
    ui->lineEditEditPaperAuthors->setText(paper["authors"].toString());
    ui->lineEditEditPaperYear->setText(paper["year"].toVariant().toString());
    
    QString message = QString("✅ 论文信息加载成功！\n\n当前信息：\n标题: %1\n作者: %2\n年份: %3\n\n可以修改后点击\"更新论文信息\"")
                      .arg(paper["title"].toString())
                      .arg(paper["authors"].toString("未知"))
                      .arg(paper["year"].toVariant().toString());
    showMessage(message);
}

void MainWindow::onUpdatePaperFinished(const QJsonObject &paper)
{
    QString message = QString("✅ 论文信息更新成功！\n\n新信息：\n标题: %1\n作者: %2\n年份: %3")
                      .arg(paper["title"].toString())
                      .arg(paper["authors"].toString("未知"))
                      .arg(paper["year"].toVariant().toString());
    showMessage(message);
    
    ui->lineEditEditPaperTitle->clear();
    ui->lineEditEditPaperAuthors->clear();
    ui->lineEditEditPaperYear->clear();
}

void MainWindow::onDeletePaperFinished(const QJsonObject &result)
{
    showMessage("✅ 论文删除成功！\n\n已删除：\n- PDF 文件\n- 笔记文件\n- 向量索引\n- 数据库记录");
}

void MainWindow::onGenerateNoteFinished(const QJsonObject &result)
{
    QString noteContent = result["note_draft"].toString();
    ui->textEditNoteContent->setPlainText(noteContent);
    showMessage("✅ 笔记生成成功！\n\n可以编辑后点击\"保存笔记\"或\"更新笔记\"");
}

void MainWindow::onGetNoteFinished(const QJsonObject &result)
{
    QString noteContent = result["note_content"].toString();
    ui->textEditNoteContent->setPlainText(noteContent);
    
    QString title = result["paper_title"].toString();
    showMessage(QString("✅ 笔记加载成功！\n\n论文标题: %1").arg(title));
}

void MainWindow::onSaveNoteFinished(const QJsonObject &result)
{
    showMessage("✅ 笔记保存成功！\n\n笔记已向量化并存入知识库");
}

void MainWindow::onUpdateNoteFinished(const QJsonObject &result)
{
    showMessage("✅ 笔记更新成功！\n\n向量索引已重建");
}

void MainWindow::onDeleteNoteFinished(const QJsonObject &result)
{
    ui->textEditNoteContent->clear();
    showMessage("✅ 笔记删除成功！\n\n已删除：\n- 笔记文件\n- 向量索引\n\n论文本身保留");
}

void MainWindow::onChatFinished(const QJsonObject &result)
{
    QString response = result["response"].toString();
    
    ui->textEditChatHistory->append("<b>Agent:</b> " + response);
    ui->textEditChatHistory->append("");
    
    QJsonObject userMsg;
    userMsg["role"] = "user";
    userMsg["content"] = ui->lineEditChatInput->text();
    m_chatHistory.append(userMsg);
    
    QJsonObject assistantMsg;
    assistantMsg["role"] = "assistant";
    assistantMsg["content"] = response;
    m_chatHistory.append(assistantMsg);
    
    showMessage("✅ 回答完成");
}

void MainWindow::onSemanticSearchFinished(const QJsonArray &results)
{
    if (results.isEmpty()) {
        showMessage("未找到相关笔记");
        return;
    }
    
    QString message = QString("找到 %1 条相关笔记：\n\n").arg(results.size());
    for (int i = 0; i < results.size(); ++i) {
        QJsonObject result = results[i].toObject();
        message += QString("%1. [论文ID: %2] 相似度: %3\n内容: %4\n\n")
                   .arg(i + 1)
                   .arg(result["paper_id"].toInt())
                   .arg(result["score"].toDouble(), 0, 'f', 4)
                   .arg(result["content"].toString());
    }
    showMessage(message);
}

void MainWindow::onErrorOccurred(const QString &error)
{
    showMessage("❌ 错误: " + error, true);
}

void MainWindow::showMessage(const QString &message, bool isError)
{
    if (isError) {
        ui->textEditResult->setStyleSheet("color: red;");
    } else {
        ui->textEditResult->setStyleSheet("color: black;");
    }
    ui->textEditResult->setPlainText(message);
}
