---
title: 如何优雅地使用 Spock 框架写单测
description: 使用数据表、异常断言和 Mock 验证一个 Java 服务，并通过 Maven 运行。
date: 2024-07-26
update_date:
  - 2024-07-26
  - 2024-10-08
  - 2026-09-06
  - 2026-12-24
draft: false
author: JackyLee
tags: [Java, Groovy, Spock, 单元测试]
---

假设一个服务负责给用户改名。需要验证名称是否合法，还要确认合法请求确实调用了保存接口。下面用一个可以单独运行的 Maven 项目，依次练习 Spock 的数据表、异常断言和 Mock 交互。

示例使用 JDK 17、Spock 2.4 和 Groovy 5。已有项目应按其 JDK、Groovy 和构建工具选择兼容版本，不要只替换 `spock-core` 的版本号。原笔记使用的是 Spock 1.3、Groovy 2.4 和 PowerMock，依赖与运行方式属于旧版本组合。

## 建立最小项目

目录结构如下。

```text
spock-demo/
├── pom.xml
├── src/main/java/demo/UserService.java
└── src/test/groovy/demo/UserServiceSpec.groovy
```

创建 `pom.xml`。GMavenPlus 编译 Groovy 测试，Surefire 的包含规则让 `*Spec` 也参与测试发现。

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>demo</groupId>
  <artifactId>spock-demo</artifactId>
  <version>1.0-SNAPSHOT</version>
  <properties>
    <maven.compiler.release>17</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <dependencies>
    <dependency>
      <groupId>org.spockframework</groupId>
      <artifactId>spock-core</artifactId>
      <version>2.4-groovy-5.0</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
  <build>
    <plugins>
      <plugin>
        <groupId>org.apache.maven.plugins</groupId>
        <artifactId>maven-compiler-plugin</artifactId>
        <version>3.14.1</version>
      </plugin>
      <plugin>
        <groupId>org.codehaus.gmavenplus</groupId>
        <artifactId>gmavenplus-plugin</artifactId>
        <version>4.2.1</version>
        <configuration><targetBytecode>17</targetBytecode></configuration>
        <executions>
          <execution>
            <goals><goal>compileTests</goal></goals>
          </execution>
        </executions>
      </plugin>
      <plugin>
        <groupId>org.apache.maven.plugins</groupId>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.5.4</version>
        <configuration>
          <includes><include>**/*Test.java</include><include>**/*Spec.java</include></includes>
        </configuration>
      </plugin>
    </plugins>
  </build>
</project>
```

## 写一个待测试的服务

在 `src/main/java/demo/UserService.java` 中写入。

```java
package demo;

public class UserService {
    public interface UserRepository {
        void save(long id, String name);
    }

    private final UserRepository repository;

    public UserService(UserRepository repository) {
        this.repository = repository;
    }

    public String rename(long id, String name) {
        if (id <= 0 || name == null || name.isBlank()) {
            throw new IllegalArgumentException("invalid user");
        }
        String normalized = name.trim();
        repository.save(id, normalized);
        return normalized;
    }
}
```

## 用数据表验证有效输入

在 `src/test/groovy/demo/UserServiceSpec.groovy` 中写入下面完整测试类。

```groovy
package demo

import spock.lang.Specification
import spock.lang.Unroll

class UserServiceSpec extends Specification {
    def repository = Mock(UserService.UserRepository)
    def service = new UserService(repository)

    @Unroll
    def "rename trims '#input' to '#expected'"() {
        when:
        def result = service.rename(1L, input)

        then:
        result == expected
        1 * repository.save(1L, expected)

        where:
        input      || expected
        ' Alice '  || 'Alice'
        'Bob'      || 'Bob'
    }

    def "rejects invalid input without saving"() {
        when:
        service.rename(id, name)

        then:
        def error = thrown(IllegalArgumentException)
        error.message == 'invalid user'
        0 * repository.save(_, _)

        where:
        id | name
        0L | 'Alice'
        1L | null
        1L | '   '
    }
}
```

`where` 的每行都会运行一次。有效输入的测试同时检查返回值和保存方法的调用次数及参数。异常测试使用 `thrown` 获取异常，再验证消息，同时确认不会执行保存。每次迭代都会获得独立的测试实例。

## 运行并检查结果

在项目根目录执行。

```sh
java -version
mvn test
```

确认 Maven 使用的是 JDK 17。示例中有 5 组数据，使用本例版本运行时，Surefire 显示 7 个测试、0 个失败和 0 个错误，其中包含参数化测试的容器。若没有发现测试，先检查 `src/test/groovy`、类名 `UserServiceSpec` 和 Surefire 包含规则。若编译失败，检查 Spock、Groovy 及 JDK 的兼容版本。

## 关于静态方法 Mock

原稿通过 Spock 1.3、JUnit 4 Runner 和 PowerMock 演示静态方法 Mock，不能把这组依赖直接套到本例的 Spock 2。优先考虑把静态依赖封装为可注入接口。确实需要静态 Mock 时，根据项目所用 Spock 版本和 mock maker 查阅[官方静态 Mock 文档](https://spockframework.org/spock/docs/2.4/interaction_based_testing.html#_static_mocks)，确认依赖、作用范围及线程限制后再使用。

## 参考资料

- [Spock 2.4 文档](https://spockframework.org/spock/docs/2.4/)
- [Spock 官方示例项目](https://github.com/spockframework/spock-example)
- [Maven Surefire 的 Spock 示例](https://maven.apache.org/surefire/maven-surefire-plugin/examples/spock.html)
- [Spock 单元测试框架介绍及实践](https://tech.meituan.com/2021/08/06/spock-practice-in-meituan.html)
- [Groovy 测试指南](https://groovys.readthedocs.io/zh/latest/GettingStarted/Testing-guide.html) #todo
- [Groovy 脚本测试参考](https://juejin.cn/post/7208085491244793916) #todo
