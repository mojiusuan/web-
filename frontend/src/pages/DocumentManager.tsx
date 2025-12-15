import React, { useState } from 'react';
import { 
  Card, 
  Button, 
  Upload, 
  Table, 
  Space, 
  Modal, 
  Form, 
  Input, 
  message,
  Popconfirm,
  Tag,
  Typography,
  Spin,
  Select,
  DatePicker,
  Row,
  Col
} from 'antd';
import type { UploadProps } from 'antd';
import type { Dayjs } from 'dayjs';
import { 
  UploadOutlined, 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined, 
  DownloadOutlined,
  FolderOutlined,
  FileOutlined,
  SearchOutlined,
  FilterOutlined,
  ClearOutlined
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';
import { documentApi, folderApi } from '../services/api';
import axios from 'axios';

// 动态API地址配置函数
const getApiBaseUrl = () => {
  const hostname = window.location.hostname;
  const protocol = window.location.protocol;
  const port = protocol === 'https:' ? '8443' : '5000';
  
  if (hostname === 'localhost' || hostname === '127.0.0.1') {
    return `${protocol}//${hostname}:${port}`;
  }
  
  if (hostname.match(/^192\.168\./) || hostname.match(/^10\./) || hostname.match(/^172\./)) {
    return `${protocol}//${hostname}:${port}`;
  }
  
  return `${protocol}//${hostname}:${port}`;
};

const { Title } = Typography;

interface Document {
  id: number;
  title: string;
  filename: string; // This is the unique filename on the server
  original_filename: string; // This is the original filename
  file_size: number;
  file_type: string;
  created_at: string;
  updated_at: string;
  folder_id: number | null;
}

interface Folder {
  id: number;
  name: string;
  parent_id?: number;
  created_at: string;
}

const DocumentManager: React.FC = () => {
  const { user } = useAuth();
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [isFolderModalVisible, setIsFolderModalVisible] = useState(false);
  const [isAdvancedSearchVisible, setIsAdvancedSearchVisible] = useState(false);
  const [editingDocument, setEditingDocument] = useState<Document | null>(null);
  const [form] = Form.useForm();
  const [folderForm] = Form.useForm();
  const [searchForm] = Form.useForm();
  const queryClient = useQueryClient();

  // 搜索和筛选状态
  const [searchText, setSearchText] = useState('');
  const [selectedFileType, setSelectedFileType] = useState<string | undefined>(undefined);
  const [selectedFolder, setSelectedFolder] = useState<number | undefined>(undefined);
  const [dateRange, setDateRange] = useState<[Dayjs, Dayjs] | undefined>(undefined);

  // 获取文档列表
  const { data: documentsData, isLoading: documentsLoading } = useQuery({
    queryKey: ['documents'],
    queryFn: () => documentApi.getDocuments(),
  });

  // 获取文件夹列表
  const { data: foldersData, isLoading: foldersLoading } = useQuery({
    queryKey: ['folders'],
    queryFn: () => folderApi.getFolders(),
  });

  const documents = (documentsData as any)?.documents || [];
  const folders = (foldersData as any)?.folders || [];

  console.log('文档管理数据:', { documentsData, documents, foldersData, folders }); // 调试日志

  // 筛选和搜索逻辑
  const filteredDocuments = documents.filter((doc: Document) => {
    // 搜索文本筛选
    if (searchText) {
      const searchLower = searchText.toLowerCase();
      const matchesTitle = doc.title.toLowerCase().includes(searchLower);
      const matchesFilename = doc.original_filename.toLowerCase().includes(searchLower);
      if (!matchesTitle && !matchesFilename) return false;
    }

    // 文件类型筛选
    if (selectedFileType) {
      if (doc.file_type.toLowerCase() !== selectedFileType.toLowerCase()) return false;
    }

    // 文件夹筛选
    if (selectedFolder !== undefined) {
      if (selectedFolder === null) {
        // 筛选根目录
        if (doc.folder_id !== null) return false;
      } else {
        // 筛选指定文件夹
        if (doc.folder_id !== selectedFolder) return false;
      }
    }

    // 日期范围筛选
    if (dateRange && dateRange[0] && dateRange[1]) {
      const docDate = new Date(doc.created_at);
      const startDate = dateRange[0].toDate();
      const endDate = dateRange[1].toDate();
      if (docDate < startDate || docDate > endDate) return false;
    }

    return true;
  });

  // 获取所有文件类型用于筛选
  const fileTypes: string[] = Array.from(new Set(documents.map((doc: Document) => doc.file_type.toUpperCase())));

  // 清除筛选
  const clearFilters = () => {
    setSearchText('');
    setSelectedFileType(undefined);
    setSelectedFolder(undefined);
    setDateRange(undefined);
  };

  // 删除文档
  const deleteDocumentMutation = useMutation({
    mutationFn: (id: number) => documentApi.deleteDocument(id),
    onSuccess: () => {
      message.success('文档删除成功');
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard-stats'] });
    },
    onError: () => {
      message.error('文档删除失败');
    },
  });

  // 创建文件夹
  const createFolderMutation = useMutation({
    mutationFn: (data: { name: string; parent_id?: number }) => {
      console.log('创建文件夹数据:', data); // 调试日志
      return folderApi.createFolder(data.name, data.parent_id);
    },
    onSuccess: (response) => {
      console.log('文件夹创建成功响应:', response); // 调试日志
      message.success('文件夹创建成功');
      queryClient.invalidateQueries({ queryKey: ['folders'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard-stats'] });
      setIsFolderModalVisible(false);
      folderForm.resetFields();
    },
    onError: (error: any) => {
      console.error('文件夹创建失败:', error); // 调试日志
      message.error(error.response?.data?.message || '文件夹创建失败');
    },
  });

  const columns = [
    {
      title: '文件名',
      dataIndex: 'original_filename', // Display original filename
      key: 'original_filename',
      render: (text: string, record: Document) => (
        <Space>
          <FileOutlined style={{ color: '#1890ff' }} />
          {text}
        </Space>
      ),
    },
    {
      title: '大小',
      dataIndex: 'file_size',
      key: 'file_size',
      render: (size: number) => {
        if (size === 0) return '0B';
        const sizeNames = ['B', 'KB', 'MB', 'GB'];
        let i = 0;
        while (size >= 1024 && i < sizeNames.length - 1) {
          size /= 1024.0;
          i++;
        }
        return `${size.toFixed(1)}${sizeNames[i]}`;
      },
    },
    {
      title: '类型',
      dataIndex: 'file_type',
      key: 'file_type',
      render: (type: string) => (
        <Tag color="blue">{type?.toUpperCase() || 'UNKNOWN'}</Tag>
      ),
    },
    {
      title: '文件夹',
      dataIndex: 'folder_id',
      key: 'folder_id',
      render: (folderId: number) => {
        const folder = folders.find((f: Folder) => f.id === folderId);
        return (
          <Space>
            <FolderOutlined style={{ color: '#52c41a' }} />
            {folder ? folder.name : '根目录'}
          </Space>
        );
      },
    },
    {
      title: '上传时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleString(),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Space size="middle">
          <Button 
            type="link" 
            icon={<DownloadOutlined />}
            onClick={() => handleDownload(record)}
          >
            下载
          </Button>
          <Button 
            type="link" 
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个文档吗？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="link" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  const [selectedFolderId, setSelectedFolderId] = useState<number | undefined>(undefined);

  const uploadProps: UploadProps = {
    name: 'file',
    multiple: true,
    action: `${api.defaults.baseURL}/documents/upload`,
    headers: {
      'X-User-ID': user?.id?.toString() || '',
    },
    data: {
      folder_id: selectedFolderId || null
    },
    onChange(info) {
      if (info.file.status === 'done') {
        message.success(`${info.file.name} 文件上传成功`);
        queryClient.invalidateQueries({ queryKey: ['documents'] });
        queryClient.invalidateQueries({ queryKey: ['dashboard-stats'] });
        queryClient.invalidateQueries({ queryKey: ['recent-documents'] });
      } else if (info.file.status === 'error') {
        message.error(`${info.file.name} 文件上传失败`);
      }
    },
  };

  const handleEdit = (doc: any) => {
    setEditingDocument(doc);
    form.setFieldsValue({
      title: doc.title,
      folder_id: doc.folder_id
    });
    setIsModalVisible(true);
  };

  const handleDelete = (id: number) => {
    deleteDocumentMutation.mutate(id);
  };

  const handleDownload = async (doc: any) => {
    try {
      // 创建不经过拦截器的axios实例用于下载
      const downloadApi = axios.create({
        baseURL: api.defaults.baseURL,
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      // 添加用户认证头
      const user = localStorage.getItem('user');
      if (user) {
        const userData = JSON.parse(user);
        downloadApi.defaults.headers['X-User-ID'] = userData.id;
        downloadApi.defaults.headers['Authorization'] = `Bearer ${userData.id}`;
      }
      
      // 下载文件
      const response = await downloadApi.get(`/documents/${doc.id}/download`, {
        responseType: 'blob',
      });
      
      // 创建下载链接
      const url = window.URL.createObjectURL(response.data);
      const link = document.createElement('a');
      link.href = url;
      link.download = doc.original_filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      message.success('文件下载成功');
    } catch (error: any) {
      console.error('下载失败:', error);
      message.error('下载失败: ' + (error.response?.data?.message || error.message));
    }
  };

  // 更新文档
  const updateDocumentMutation = useMutation({
    mutationFn: (data: { id: number; title: string; folder_id: number | null }) =>
      documentApi.updateDocument(data.id, { title: data.title, folder_id: data.folder_id }),
    onSuccess: () => {
      message.success('文档信息更新成功');
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      setIsModalVisible(false);
      setEditingDocument(null);
      form.resetFields();
    },
    onError: (error: any) => {
      message.error(error.response?.data?.message || '文档信息更新失败');
    },
  });

  const handleModalOk = () => {
    form.validateFields().then(values => {
      if (editingDocument) {
        updateDocumentMutation.mutate({
          id: editingDocument.id,
          title: values.title,
          folder_id: values.folder_id === undefined ? null : values.folder_id
        });
      }
    });
  };

  const handleModalCancel = () => {
    setIsModalVisible(false);
    setEditingDocument(null);
    form.resetFields();
  };

  const handleFolderModalOk = () => {
    folderForm.validateFields().then(values => {
      console.log('表单验证通过的值:', values); // 调试日志
      createFolderMutation.mutate({
        name: values.name,
        parent_id: values.parent_id || undefined
      });
    });
  };

  const handleFolderModalCancel = () => {
    setIsFolderModalVisible(false);
    folderForm.resetFields();
  };

  if (documentsLoading || foldersLoading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <p style={{ marginTop: '16px' }}>加载中...</p>
      </div>
    );
  }

  return (
    <div>
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        marginBottom: '24px'
      }}>
        <Title level={2} style={{ margin: 0 }}>
          文档管理
        </Title>
        <Space>
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            onClick={() => setIsFolderModalVisible(true)}
          >
            新建文件夹
          </Button>
          <Space.Compact>
            <Select
              placeholder="选择上传文件夹"
              style={{ width: 150 }}
              value={selectedFolderId}
              onChange={setSelectedFolderId}
              allowClear
            >
              <Select.Option value={undefined}>根目录</Select.Option>
              {folders.map((folder: Folder) => (
                <Select.Option key={folder.id} value={folder.id}>
                  {folder.name}
                </Select.Option>
              ))}
            </Select>
            <Upload {...uploadProps}>
              <Button icon={<UploadOutlined />}>
                上传文档
              </Button>
            </Upload>
          </Space.Compact>
        </Space>
      </div>

      {/* 搜索和筛选区域 */}
      <Card style={{ marginBottom: '16px' }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={12} md={6}>
            <Input
              placeholder="搜索文档名称或文件名"
              prefix={<SearchOutlined />}
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              allowClear
            />
          </Col>
          <Col xs={24} sm={12} md={4}>
            <Select
              placeholder="文件类型"
              style={{ width: '100%' }}
              value={selectedFileType}
              onChange={setSelectedFileType}
              allowClear
            >
              {fileTypes.map((type: string) => (
                <Select.Option key={type} value={type.toLowerCase()}>
                  {type}
                </Select.Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={12} md={4}>
            <Select
              placeholder="文件夹"
              style={{ width: '100%' }}
              value={selectedFolder}
              onChange={setSelectedFolder}
              allowClear
            >
              <Select.Option value={null}>根目录</Select.Option>
              {folders.map((folder: Folder) => (
                <Select.Option key={folder.id} value={folder.id}>
                  {folder.name}
                </Select.Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <DatePicker.RangePicker
              style={{ width: '100%' }}
              placeholder={['开始日期', '结束日期']}
              value={dateRange}
              onChange={(dates) => {
                setDateRange(dates as [Dayjs, Dayjs] | undefined);
              }}
            />
          </Col>
          <Col xs={24} sm={12} md={4}>
            <Space>
              <Button 
                icon={<FilterOutlined />}
                onClick={() => setIsAdvancedSearchVisible(true)}
              >
                高级搜索
              </Button>
              <Button 
                icon={<ClearOutlined />} 
                onClick={clearFilters}
                disabled={!searchText && !selectedFileType && selectedFolder === undefined && !dateRange}
              >
                清除筛选
              </Button>
              <Tag color="blue">
                共 {filteredDocuments.length} 个文档
              </Tag>
            </Space>
          </Col>
        </Row>
      </Card>

      <Card>
        <Table
          columns={columns}
          dataSource={filteredDocuments}
          rowKey="id"
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`,
          }}
        />
      </Card>

      {/* 编辑文档模态框 */}
      <Modal
        title="编辑文档信息"
        open={isModalVisible}
        onOk={handleModalOk}
        onCancel={handleModalCancel}
        okText="保存"
        cancelText="取消"
      >
        <Form form={form} layout="vertical">
          <Form.Item
            name="title"
            label="文档标题"
            rules={[{ required: true, message: '请输入文档标题' }]}
          >
            <Input />
          </Form.Item>
          <Form.Item
            name="folder_id"
            label="文件夹"
          >
            <Select placeholder="选择文件夹" allowClear>
              <Select.Option value={undefined}>根目录</Select.Option>
              {folders.map((folder: Folder) => (
                <Select.Option key={folder.id} value={folder.id}>
                  {folder.name}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>
        </Form>
      </Modal>

      {/* 创建文件夹模态框 */}
      <Modal
        title="新建文件夹"
        open={isFolderModalVisible}
        onOk={handleFolderModalOk}
        onCancel={handleFolderModalCancel}
        okText="创建"
        cancelText="取消"
      >
        <Form form={folderForm} layout="vertical">
          <Form.Item
            name="name"
            label="文件夹名称"
            rules={[{ required: true, message: '请输入文件夹名称' }]}
          >
            <Input placeholder="请输入文件夹名称" />
          </Form.Item>
          <Form.Item
            name="parent_id"
            label="父文件夹"
          >
            <Select placeholder="选择父文件夹（可选）" allowClear>
              <Select.Option value={undefined}>根目录</Select.Option>
              {folders.map((folder: Folder) => (
                <Select.Option key={folder.id} value={folder.id}>
                  {folder.name}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>
        </Form>
      </Modal>

      {/* 高级搜索模态框 */}
      <Modal
        title="高级搜索"
        open={isAdvancedSearchVisible}
        onOk={() => {
          searchForm.validateFields().then(values => {
            setSearchText(values.searchText || '');
            setSelectedFileType(values.fileType);
            setSelectedFolder(values.folder);
            setDateRange(values.dateRange);
            setIsAdvancedSearchVisible(false);
          });
        }}
        onCancel={() => {
          setIsAdvancedSearchVisible(false);
          searchForm.resetFields();
        }}
        okText="搜索"
        cancelText="取消"
        width={600}
      >
        <Form form={searchForm} layout="vertical">
          <Form.Item
            name="searchText"
            label="搜索关键词"
          >
            <Input placeholder="搜索文档名称或文件名" />
          </Form.Item>
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="fileType"
                label="文件类型"
              >
                <Select placeholder="选择文件类型" allowClear>
                  {fileTypes.map((type: string) => (
                    <Select.Option key={type} value={type.toLowerCase()}>
                      {type}
                    </Select.Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="folder"
                label="文件夹"
              >
                <Select placeholder="选择文件夹" allowClear>
                  <Select.Option value={null}>根目录</Select.Option>
                  {folders.map((folder: Folder) => (
                    <Select.Option key={folder.id} value={folder.id}>
                      {folder.name}
                    </Select.Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Form.Item
            name="dateRange"
            label="上传日期范围"
          >
            <DatePicker.RangePicker style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default DocumentManager;
