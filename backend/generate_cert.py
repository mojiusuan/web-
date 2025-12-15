#!/usr/bin/env python3
"""
生成SSL证书脚本
用于HTTPS支持
"""

import os
import subprocess
import sys
import ipaddress

def generate_ssl_certificate():
    """生成SSL证书"""
    try:
        # 检查是否安装了cryptography库
        try:
            from cryptography import x509
            from cryptography.x509.oid import NameOID
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import rsa
            from datetime import datetime, timedelta
        except ImportError:
            print("正在安装cryptography库...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "cryptography"])
            from cryptography import x509
            from cryptography.x509.oid import NameOID
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import rsa
            from datetime import datetime, timedelta

        # 生成私钥
        print("生成私钥...")
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )

        # 创建证书
        print("创建证书...")
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "CN"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Beijing"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "Beijing"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "DocumentSystem"),
            x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
        ])

        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.utcnow()
        ).not_valid_after(
            datetime.utcnow() + timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.DNSName("127.0.0.1"),
                x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256())

        # 保存私钥
        print("保存私钥到 key.pem...")
        with open("key.pem", "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))

        # 保存证书
        print("保存证书到 cert.pem...")
        with open("cert.pem", "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))

        print("✅ SSL证书生成成功！")
        print("📁 证书文件：cert.pem")
        print("🔑 私钥文件：key.pem")
        print("⏰ 有效期：1年")
        print("🌐 支持域名：localhost, 127.0.0.1")
        
        return True

    except Exception as e:
        print(f"❌ 生成SSL证书失败：{str(e)}")
        return False

if __name__ == "__main__":
    generate_ssl_certificate()
