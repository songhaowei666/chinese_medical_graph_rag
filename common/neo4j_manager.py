from neo4j import GraphDatabase
from common.config import Config
from tqdm import tqdm
import json

conf = Config()

class Neo4jClient:
    #建立连接对象
    def __init__(self, url, user, password):
        self.driver = GraphDatabase.driver(url, auth=(user, password))
    #释放连接意向
    def __del__(self):
        if self.driver is not None:
            self.driver.close()
    #执行cypher 语句,获取结果
    def run_cypher(self, cypher, parameters=None):
        with self.driver.session() as session:
            result = session.run(cypher, parameters)
            return list(result)

    def close(self):
        if self.driver is not None:
            self.driver.close()


if __name__ == '__main__':
    client = Neo4jClient(conf.NEO4J_URI, conf.NEO4J_USER, conf.NEO4J_PASSWORD)

    print("=== 测试用例1: 查询单个节点 ===")
    cypher = "MATCH (n) RETURN n LIMIT 1"
    result = client.run_cypher(cypher)
    print(f"查询结果数量: {len(result)}")
    if result:
        print(f"第一条记录: {result[0].data()}")

    print("\n=== 测试用例2: 带参数的查询 ===")
    cypher = "MATCH (n {name: $name}) RETURN n"
    result = client.run_cypher(cypher, {"name": "Herb"})
    print(f"查询结果数量: {len(result)}")

    # print("\n=== 测试用例3: 统计节点数量 ===")
    # cypher = "MATCH (n) RETURN count(n) as total"
    # result = client.run_cypher(cypher)
    # if result:
    #     print(f"节点总数: {result[0]['total']}")
    #
    # print("\n=== 测试用例4: 查询所有节点和关系 ===")
    # cypher = "MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 5"
    # result = client.run_cypher(cypher)
    # print(f"关系数量: {len(result)}")

    client.close()
    print("\n所有测试用例执行完成!")
