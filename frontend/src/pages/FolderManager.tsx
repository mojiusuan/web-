import React, { useState } from 'react';
import { 
  Card, 
  Button, 
  Table, 
  Space, 
  Modal, 
  Form, 
  Input, 
  message,
  Popconfirm,
  Typography,
  Spin,
  Select,
  Tree,
  Breadcrumb
} from 'antd';
import { useAuth } from '../contexts/AuthContext';
import { folderApi } from '../services/api';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  FolderOutlined, 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined,
  HomeOutlined,
  FolderOpenOutlined
} from '@ant-design/icons';

const { Title } = Typography;

interface Folder {
  id: number;
  name: string;
  parent_id?: number;
  created_at: string;
  children?: Folder[];
}

const FolderManager: React.FC = () => {
  const { user } = useAuth();
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [isEditModalVisible, setIsEditModalVisible] = useState(false);
  const [editingFolder, setEditingFolder] = useState<Folder | null>(null);
  const [form] = Form.useForm();
  const [editForm] = Form.useForm();
  const queryClient = useQueryClient();

  // 获取文件夹列表
  const { data: foldersData, isLoading: foldersLoading } = useQuery({
    queryKey: ['folders'],
    queryFn: () => folderApi.getFolders(),
  });

  const folders = (foldersData as any)?.folders || [];

  // 构建树形结构
  const buildFolderTree = (folders: Folder[]): Folder[] => {
    const folderMap = new Map<number, Folder & { children: Folder[] }>();
    const rootFolders: Folder[] = [];

    // 创建映射
    folders.forEach(folder => {
      folderMap.set(folder.id, { ...folder, children: [] });
    });

    // 构建树形结构
    folders.forEach(folder => {
      const folderWithChildren = folderMap.get(folder.id)!;
      if (folder.parent_id && folderMap.has(folder.parent_id)) {
        folderMap.get(folder.parent_id)!.children.push(folderWithChildren);
      } else {
        rootFolders.push(folderWithChildren);
      }
    });

    return rootFolders;
  };

  const folderTree = buildFolderTree(folders);

  // 创建文件夹
  const createFolderMutation = useMutation({
    mutationFn: (data: { name: string; parent_id?: number }) =>
      folderApi.createFolder(data.name, data.parent_id),
    onSuccess: () => {
      message.success('文件夹创建成功');
      queryClient.invalidateQueries({ queryKey: ['folders'] });
      setIsModalVisible(false);
      form.resetFields();
    },
    onError: (error: any) => {
      message.error(error.response?.data?.message || '创建失败');
    },
  });

  // 更新文件夹
  const updateFolderMutation = useMutation({
    mutationFn: (data: { id: number; name: string; parent_id?: number }) =>
      folderApi.updateFolder(data.id, { name: data.name, parent_id: data.parent_id }),
    onSuccess: () => {
      message.success('文件夹更新成功');
      queryClient.invalidateQueries({ queryKey: ['folders'] });
      setIsEditModalVisible(false);
      setEditingFolder(null);
      editForm.resetFields();
    },
    onError: (error: any) => {
      message.error(error.response?.data?.message || '更新失败');
    },
  });

  // 删除文件夹
  const deleteFolderMutation = useMutation({
    mutationFn: (id: number) => folderApi.deleteFolder(id),
    onSuccess: () => {
      message.success('文件夹删除成功');
      queryClient.invalidateQueries({ queryKey: ['folders'] });
    },
    onError: (error: any) => {
      message.error(error.response?.data?.message || '删除失败');
    },
  });

  const handleCreateFolder = () => {
    setIsModalVisible(true);
  };

  const handleEditFolder = (folder: Folder) => {
    setEditingFolder(folder);
    editForm.setFieldsValue({
      name: folder.name,
      parent_id: folder.parent_id
    });
    setIsEditModalVisible(true);
  };

  const handleDeleteFolder = (id: number) => {
    deleteFolderMutation.mutate(id);
  };

  const handleModalOk = () => {
    form.validateFields().then(values => {
      createFolderMutation.mutate({
        name: values.name,
        parent_id: values.parent_id || undefined
      });
    });
  };

  const handleEditModalOk = () => {
    editForm.validateFields().then(values => {
      if (editingFolder) {
        updateFolderMutation.mutate({
          id: editingFolder.id,
          name: values.name,
          parent_id: values.parent_id || undefined
        });
      }
    });
  };

  const handleModalCancel = () => {
    setIsModalVisible(false);
    form.resetFields();
  };

  const handleEditModalCancel = () => {
    setIsEditModalVisible(false);
    setEditingFolder(null);
    editForm.resetFields();
  };

  // 表格列定义
  const columns = [
    {
      title: '文件夹名称',
      dataIndex: 'name',
      key: 'name',
      render: (name: string, record: Folder) => (
        <Space>
          <FolderOutlined style={{ color: '#52c41a' }} />
          {name}
        </Space>
      ),
    },
    {
      title: '父文件夹',
      dataIndex: 'parent_id',
      key: 'parent_id',
      render: (parentId: number) => {
        if (!parentId) return '根目录';
        const parentFolder = folders.find((f: Folder) => f.id === parentId);
        return parentFolder ? parentFolder.name : '未知';
      },
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleString(),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Folder) => (
        <Space>
          <Button 
            type="link" 
            icon={<EditOutlined />}
            onClick={() => handleEditFolder(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个文件夹吗？"
            description="删除后，文件夹内的所有文档将移动到根目录"
            onConfirm={() => handleDeleteFolder(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button 
              type="link" 
              danger 
              icon={<DeleteOutlined />}
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  if (foldersLoading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Title level={3} style={{ margin: 0 }}>
            <FolderOutlined style={{ marginRight: '8px' }} />
            文件夹管理
          </Title>
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            onClick={handleCreateFolder}
          >
            新建文件夹
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={folders}
          rowKey="id"
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 个文件夹`,
          }}
        />
      </Card>

      {/* 创建文件夹模态框 */}
      <Modal
        title="新建文件夹"
        open={isModalVisible}
        onOk={handleModalOk}
        onCancel={handleModalCancel}
        confirmLoading={createFolderMutation.isPending}
      >
        <Form form={form} layout="vertical">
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
              {folders.map((folder: Folder) => (
                <Select.Option key={folder.id} value={folder.id}>
                  {folder.name}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>
        </Form>
      </Modal>

      {/* 编辑文件夹模态框 */}
      <Modal
        title="编辑文件夹"
        open={isEditModalVisible}
        onOk={handleEditModalOk}
        onCancel={handleEditModalCancel}
        confirmLoading={updateFolderMutation.isPending}
      >
        <Form form={editForm} layout="vertical">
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
              {folders
                .filter((folder: Folder) => folder.id !== editingFolder?.id)
                .map((folder: Folder) => (
                  <Select.Option key={folder.id} value={folder.id}>
                    {folder.name}
                  </Select.Option>
                ))}
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default FolderManager;
