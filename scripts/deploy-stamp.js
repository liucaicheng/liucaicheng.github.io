/* 生成 /deploy.txt，内容是本次构建的提交号。
 * GitHub Actions 里有 GITHUB_SHA；publish.py 轮询这个文件判断新版本是否已上线，
 * 不必调用有每小时 60 次限额的 GitHub API。本地构建时写 "local"。 */
hexo.extend.generator.register('deploy-stamp', () => ({
  path: 'deploy.txt',
  data: (process.env.GITHUB_SHA || 'local') + '\n'
}));
