---
title: Ansible：使用 Playbook 批量下发配置
description: 使用主机清单和 Playbook，在测试节点验证可重复执行的配置下发。
date: 2026-10-03
update_date:
  - 2026-10-03
  - 2026-10-09
  - 2026-12-24
draft: false
author: JackyLee
tags: [Ansible, 自动化, 运维]
---

需要把同一份应用配置分发到多台 Linux 主机时，可以用 Ansible 定义目标主机和期望的文件状态，再从一台控制机执行。下面先在一台测试机上验证，确认结果后再逐步扩大范围。

Ansible 在控制端读取 inventory（主机清单）和 YAML Playbook，Linux 受管节点通常通过 SSH 连接并需要 Python，无需常驻 Ansible agent。其他方式的取舍见[主机配置管理工具对比](docs/app/ops/compare-configuration-management.md)。

本文示例尚未连接实际主机验证。测试会创建 `/etc/example-app` 并写入配置文件，只在有权限的测试环境执行。若路径已存在，先确认现有内容和恢复方法。

## 准备控制端和测试节点

控制端可以使用 Linux、macOS 或 Windows 的 WSL。已有 pipx 时，可以安装 Ansible 社区包并检查版本。

```sh
pipx install --include-deps ansible
ansible --version
ansible-playbook --version
```

测试节点需要 SSH 可达、有可用 Python，登录账户可以通过 sudo 提权。先按环境配置 SSH 认证与主机身份校验，不要把密码、私钥或令牌写入清单。安装与受管节点要求参见[官方安装指南](https://docs.ansible.com/projects/ansible/latest/installation_guide/intro_installation.html)。

## 创建清单和 Playbook

在控制端新建 `inventory.ini`。`192.0.2.10` 是文档示例地址，`deploy` 是示例账户，实际使用时替换为有权限的测试节点与用户。

```ini
[web]
node1 ansible_host=192.0.2.10 ansible_user=deploy
```

在同一目录新建 `site.yml`。第一个任务创建目录，第二个任务管理配置内容和权限。

```yaml
---
- name: Manage example configuration
  hosts: web
  become: true
  tasks:
    - name: Ensure configuration directory exists
      ansible.builtin.file:
        path: /etc/example-app
        state: directory
        owner: root
        group: root
        mode: '0755'

    - name: Write configuration
      ansible.builtin.copy:
        dest: /etc/example-app/app.conf
        content: "log_level=info\n"
        owner: root
        group: root
        mode: '0644'
```

实际项目中应按需要调整文件所有者和权限。已有同路径文件时，`copy` 会按期望内容覆盖，预览差异前先确认影响。

## 检查目标和预计变更

先查看清单、检查连接和 Playbook 语法，再限定测试节点运行检查模式。

```sh
ansible-inventory -i inventory.ini --graph
ansible web -i inventory.ini -m ansible.builtin.ping --limit node1
ansible-playbook -i inventory.ini site.yml --syntax-check
ansible-playbook -i inventory.ini site.yml --check --diff --limit node1 -K
```

`ansible.builtin.ping` 检查登录与远端 Python 是否可用，不是 ICMP ping。`-K` 提示输入 sudo 密码，使用免密 sudo 的环境可以省略。

`--check` 是模拟，只有支持该模式的模块才能预测相应变化。示例目录尚不存在时，检查模式不会实际创建目录，后面的文件任务可能无法完整模拟。某些任务也可能显式禁用检查模式，运行前应检查 Playbook。`--diff` 可能输出敏感文件内容，配置含秘密时不要启用，并按需使用 `no_log`。详见[检查模式说明](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)。

## 在一台测试节点执行

确认目标、覆盖范围和预计变更后，执行 Playbook。

```sh
ansible-playbook -i inventory.ini site.yml --limit node1 -K
```

检查输出中 `node1` 没有 `unreachable` 或 `failed`，并在测试节点确认 `/etc/example-app/app.conf` 的内容及权限符合预期。再次运行相同命令；如果环境没有其他变化，示例任务通常应显示 `changed=0`。如果仍发生变化，先检查具体任务和目标状态。

确认测试节点结果后，再根据实际清单选择下一批目标。批量操作不是事务，也不会自动回滚；运行前应准备适合业务的备份与恢复方式。

## 常见问题

| 现象 | 检查方向 |
| --- | --- |
| 节点显示 unreachable | 地址、SSH 认证、主机身份校验和网络连通性 |
| ping 模块失败 | 登录账户权限与远端 Python 是否可用 |
| sudo 失败 | 用户提权权限，是否需要 `-K` 或其他环境配置 |
| 检查模式报目标目录不存在 | 目录创建任务未实际执行，确认后在测试环境验证 |
| 每次运行仍有 changed | 检查模块参数和外部变化。使用 `shell` 不会自动获得幂等性 |

## 参考资料

- [Ansible 官方文档](https://docs.ansible.com/projects/ansible/latest/)
- [项目源码](https://github.com/ansible/ansible)
- [主机清单入门](https://docs.ansible.com/projects/ansible/latest/getting_started/get_started_inventory.html)
- [Playbook 入门](https://docs.ansible.com/projects/ansible/latest/getting_started/get_started_playbook.html)
- [检查模式与差异模式](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)
