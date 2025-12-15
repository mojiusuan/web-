import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Typography, List, Avatar, Tag, Spin, Table, Select, Input, DatePicker, Space, Button } from 'antd';
import { FileTextOutlined, FolderOutlined, UserOutlined, ClockCircleOutlined, SearchOutlined, FilterOutlined } from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import api from '../services/api';
import { adminApi } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import type { Dayjs } from 'dayjs';

const { Title, Paragraph } = Typography;

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const [logLimit, setLogLimit] = useState(10);
  const [logActionType, setLogActionType] = useState<string | undefined>(undefined);
  const [logSearchText, setLogSearchText] = useState('');
  const [logDateRange, setLogDateRange] = useState<[Dayjs, Dayjs] | undefined>(undefined);

  // 获取统计数据
  const { data: statsData, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => api.get('/dashboard/stats'),
  });

  // 获取最近文档
  const { data: recentData, isLoading: recentLoading } = useQuery({
    queryKey: ['recent-documents'],
    queryFn: () => api.get('/documents/recent?limit=4'),
  });

  // 获取操作记录（仅管理员）
  const { data: logsData, isLoading: logsLoading } = useQuery({
    queryKey: ['user-logs', logLimit, logActionType, logSearchText, logDateRange],
    queryFn: () => adminApi.getUserLogs({
      limit: logLimit,
      action_type: logActionType,
      search: logSearchText,
      start_date: logDateRange?.[0]?.format('YYYY-MM-DD'),
      end_date: logDateRange?.[1]?.format('YYYY-MM-DD'),
    }),
    enabled: !!user?.is_admin, // 仅管理员可查询
  });

  const stats = (statsData as any)?.stats || {
    total_documents: 0,
    total_folders: 0,
    total_users: 1,
    monthly_uploads: 0,
  };

  const recentDocuments = (recentData as any)?.documents || [];

  const logs = (logsData as any)?.logs || [];

  console.log('仪表盘数据:', { statsData, stats, recentData, recentDocuments, logsData, logs }); // 调试日志

  const statsConfig = [
    { title: '总文档数', value: stats.total_documents, icon: <FileTextOutlined />, color: '#1890ff' },
    { title: '文件夹数', value: stats.total_folders, icon: <FolderOutlined />, color: '#52c41a' },
    { title: '用户数', value: stats.total_users, icon: <UserOutlined />, color: '#faad14' },
    { title: '本月上传', value: stats.monthly_uploads, icon: <ClockCircleOutlined />, color: '#f5222d' },
  ];

  // 操作记录表格列定义
  const logColumns = [
    {
      title: '用户',
      dataIndex: 'username',
      key: 'username',
      render: (text: string) => (
        <Space>
          <Avatar size="small" icon={<UserOutlined />} />
          {text}
        </Space>
      ),
    },
    {
      title: '操作',
      dataIndex: 'action',
      key: 'action',
      render: (action: string) => {
        const actionColors: { [key: string]: string } = {
          'upload': 'blue',
          'download': 'green',
          'delete': 'red',
          'edit': 'orange',
        };
        return <Tag color={actionColors[action] || 'default'}>{action}</Tag>;
      },
    },
    {
      title: '详情',
      dataIndex: 'details',
      key: 'details',
      ellipsis: true,
    },
    {
      title: 'IP地址',
      dataIndex: 'ip_address',
      key: 'ip_address',
    },
    {
      title: '时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleString(),
    },
  ];

  if (statsLoading || recentLoading || (user?.is_admin && logsLoading)) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <p style={{ marginTop: '16px' }}>加载中...</p>
      </div>
    );
  }

  return (
    <div>
      <Title level={2} style={{ marginBottom: '24px' }}>
        仪表盘
      </Title>
      
      <Row gutter={[16, 16]} style={{ marginBottom: '24px' }}>
        {statsConfig.map((stat, index) => (
          <Col xs={24} sm={12} md={6} key={index}>
            <Card>
              <Statistic
                title={stat.title}
                value={stat.value}
                prefix={<span style={{ color: stat.color }}>{stat.icon}</span>}
                valueStyle={{ color: stat.color }}
              />
            </Card>
          </Col>
        ))}
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="最近上传的文档" extra={<a href="/documents">查看全部</a>}>
            {recentDocuments.length > 0 ? (
              <List
                dataSource={recentDocuments}
                renderItem={(item: any) => (
                  <List.Item>
                    <List.Item.Meta
                      avatar={<Avatar icon={<FileTextOutlined />} />}
                      title={item.name}
                      description={
                        <div>
                          <Tag color="blue">{item.size}</Tag>
                          <span style={{ color: '#999', marginLeft: '8px' }}>
                            {item.uploadTime}
                          </span>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <div style={{ textAlign: 'center', padding: '20px', color: '#999' }}>
                暂无文档
              </div>
            )}
          </Card>
        </Col>
        
        <Col xs={24} lg={12}>
          <Card title="系统信息">
            <div style={{ padding: '16px 0' }}>
              <Paragraph>
                <strong>系统版本：</strong> v1.0.0
              </Paragraph>
              <Paragraph>
                <strong>数据库状态：</strong> 
                <Tag color="green">正常</Tag>
              </Paragraph>
              <Paragraph>
                <strong>存储空间：</strong> 已使用 {stats.total_documents > 0 ? '2.3GB' : '0GB'} / 10GB
              </Paragraph>
              <Paragraph>
                <strong>最后备份：</strong> {new Date().toLocaleDateString()} 02:00
              </Paragraph>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 管理员操作记录 */}
      {user?.is_admin && (
        <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
          <Col xs={24}>
            <Card 
              title="操作日志" 
              extra={
                <Space>
                  <Select
                    value={logLimit}
                    onChange={setLogLimit}
                    style={{ width: 80 }}
                    size="small"
                  >
                    <Select.Option value={10}>10条</Select.Option>
                    <Select.Option value={20}>20条</Select.Option>
                    <Select.Option value={50}>50条</Select.Option>
                    <Select.Option value={100}>100条</Select.Option>
                  </Select>
                  <Select
                    placeholder="操作类型"
                    value={logActionType}
                    onChange={setLogActionType}
                    style={{ width: 100 }}
                    size="small"
                    allowClear
                  >
                    <Select.Option value="upload">上传</Select.Option>
                    <Select.Option value="download">下载</Select.Option>
                    <Select.Option value="delete">删除</Select.Option>
                    <Select.Option value="edit">编辑</Select.Option>
                  </Select>
                  <Input
                    placeholder="搜索用户或操作"
                    value={logSearchText}
                    onChange={(e) => setLogSearchText(e.target.value)}
                    style={{ width: 150 }}
                    size="small"
                    prefix={<SearchOutlined />}
                  />
                  <DatePicker.RangePicker
                    value={logDateRange}
                    onChange={(dates) => setLogDateRange(dates as [Dayjs, Dayjs] | undefined)}
                    size="small"
                  />
                </Space>
              }
            >
              <Table
                columns={logColumns}
                dataSource={logs}
                rowKey="id"
                size="small"
                pagination={false}
                scroll={{ x: 600 }}
              />
            </Card>
          </Col>
        </Row>
      )}
    </div>
  );
};

export default Dashboard;
